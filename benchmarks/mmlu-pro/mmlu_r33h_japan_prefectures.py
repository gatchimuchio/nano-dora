# SPDX-License-Identifier: Apache-2.0
"""Japanese prefectures, governmental seats and regions."""
from mmlu_knowledge_relations import KnowledgeGraph,entity
ROWS="""
Hokkaido|Sapporo|Hokkaido region
Aomori Prefecture|Aomori|Tohoku
Iwate Prefecture|Morioka|Tohoku
Miyagi Prefecture|Sendai|Tohoku
Akita Prefecture|Akita|Tohoku
Yamagata Prefecture|Yamagata|Tohoku
Fukushima Prefecture|Fukushima|Tohoku
Ibaraki Prefecture|Mito|Kanto
Tochigi Prefecture|Utsunomiya|Kanto
Gunma Prefecture|Maebashi|Kanto
Saitama Prefecture|Saitama|Kanto
Chiba Prefecture|Chiba|Kanto
Tokyo Metropolis|Shinjuku|Kanto
Kanagawa Prefecture|Yokohama|Kanto
Niigata Prefecture|Niigata|Chubu
Toyama Prefecture|Toyama|Chubu
Ishikawa Prefecture|Kanazawa|Chubu
Fukui Prefecture|Fukui|Chubu
Yamanashi Prefecture|Kofu|Chubu
Nagano Prefecture|Nagano|Chubu
Gifu Prefecture|Gifu|Chubu
Shizuoka Prefecture|Shizuoka|Chubu
Aichi Prefecture|Nagoya|Chubu
Mie Prefecture|Tsu|
Shiga Prefecture|Otsu|Kansai
Kyoto Prefecture|Kyoto|Kansai
Osaka Prefecture|Osaka|Kansai
Hyogo Prefecture|Kobe|Kansai
Nara Prefecture|Nara|Kansai
Wakayama Prefecture|Wakayama|Kansai
Tottori Prefecture|Tottori|Chugoku
Shimane Prefecture|Matsue|Chugoku
Okayama Prefecture|Okayama|Chugoku
Hiroshima Prefecture|Hiroshima|Chugoku
Yamaguchi Prefecture|Yamaguchi|Chugoku
Tokushima Prefecture|Tokushima|Shikoku
Kagawa Prefecture|Takamatsu|Shikoku
Ehime Prefecture|Matsuyama|Shikoku
Kochi Prefecture|Kochi|Shikoku
Fukuoka Prefecture|Fukuoka|Kyushu
Saga Prefecture|Saga|Kyushu
Nagasaki Prefecture|Nagasaki|Kyushu
Kumamoto Prefecture|Kumamoto|Kyushu
Oita Prefecture|Oita|Kyushu
Miyazaki Prefecture|Miyazaki|Kyushu
Kagoshima Prefecture|Kagoshima|Kyushu
Okinawa Prefecture|Naha|Okinawa region
"""
G=KnowledgeGraph("r33h_japan_prefectures",(),tuple(entity(n,seat=c,location="Japan",**({"domain":r} if r else {})) for n,c,r in (x.split("|") for x in ROWS.strip().splitlines())))
infer=G.infer
