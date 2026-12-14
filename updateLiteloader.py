#!/usr/bin/python3
'''
 Get the source files necessary for generating Forge versions
'''
from __future__ import print_function
import sys

import requests
from cachecontrol.caches import FileCache
from metautil import cachedSession

import json
from jsonobject import *
from liteloaderutil import *
import os.path
import copy

def eprint(*args, **kwargs):
    print(*args, file=sys.stderr, **kwargs)

forever_cache = FileCache('http_cache', forever=True)
sess = cachedSession(forever_cache)


# dl.liteloader.com 已长期返回 500，LiteLoader 不再更新。
# 拉取失败时回退到 meta-upstream 仓库中已有的版本列表，仅在没有缓存时才失败。
cache_path = "upstream/liteloader/versions.json"

main_json = None
try:
    # get the remote version list
    r = sess.get('http://dl.liteloader.com/versions/versions.json')
    r.raise_for_status()

    # make sure it's JSON
    main_json = r.json()
except (requests.RequestException, ValueError) as error:
    eprint("警告：无法获取 LiteLoader 版本列表：%s" % error)
    if not os.path.isfile(cache_path):
        eprint("错误：没有可用的 LiteLoader 版本列表缓存 %s" % cache_path)
        sys.exit(1)
    with open(cache_path, 'r', encoding='utf-8') as f:
        main_json = json.load(f)
    eprint("已回退到缓存：%s" % cache_path)

# make sure we understand the schema
remoteVersionlist = LiteloaderIndex(copy.deepcopy(main_json))
newStr = json.dumps(remoteVersionlist.to_json(), sort_keys=True)
origStr = json.dumps(main_json, sort_keys=True)
assert newStr == origStr

# save the json it to file
os.makedirs(os.path.dirname(cache_path), exist_ok=True)
with open(cache_path, 'w', encoding='utf-8') as f:
    json.dump(main_json, f, sort_keys=True, indent=4)
