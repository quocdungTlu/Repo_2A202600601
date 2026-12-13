
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
'''
Q2 — Trie-based dictionary with '.' wildcard search using DFS.
Run demo:
  python q2_trie_dictionary.py
'''
class TrieNode:
    __slots__ = ("children", "end")
    def __init__(self):
        self.children = {}
        self.end = False

class WordDictionary:
    def __init__(self):
        self.root = TrieNode()

    def addWord(self, word: str) -> None:
        node = self.root
        for ch in word:
            node = node.children.setdefault(ch, TrieNode())
        node.end = True

    def search(self, pattern: str) -> bool:
        def dfs(node: TrieNode, i: int) -> bool:
            if i == len(pattern):
                return node.end
            ch = pattern[i]
            if ch == '.':
                for nxt in node.children.values():
                    if dfs(nxt, i+1):
                        return True
                return False
            nxt = node.children.get(ch)
            return dfs(nxt, i+1) if nxt else False
        return dfs(self.root, 0)

def _demo():
    wd = WordDictionary()
    for w in ["mưa","mùa","nắng"]:
        wd.addWord(w)
    tests = [("mưa", True), ("m.a", True), ("n.ng", True), ("bão", False)]
    print("pattern | expected | got")
    for pat, expect in tests:
        got = wd.search(pat)
        print(f"{pat} | {expect} | {got}")

if __name__ == "__main__":
    _demo()
