# SPDX-License-Identifier: Apache-2.0
"""Provincial administrative seats of China and South Korea; stable geographic relations."""
from mmlu_knowledge_relations import KnowledgeGraph,entity
ROWS="""
Anhui|Hefei|China
Fujian|Fuzhou|China
Gansu|Lanzhou|China
Guangdong|Guangzhou|China
Guizhou|Guiyang|China
Hainan Province|Haikou|China
Hebei|Shijiazhuang|China
Heilongjiang|Harbin|China
Henan|Zhengzhou|China
Hubei|Wuhan|China
Hunan|Changsha|China
Jiangsu|Nanjing|China
Jiangxi|Nanchang|China
Jilin Province|Changchun|China
Liaoning|Shenyang|China
Qinghai|Xining|China
Shaanxi|Xi'an|China
Shandong|Jinan|China
Shanxi|Taiyuan|China
Sichuan|Chengdu|China
Yunnan|Kunming|China
Zhejiang|Hangzhou|China
Guangxi|Nanning|China
Inner Mongolia|Hohhot|China
Ningxia|Yinchuan|China
Xinjiang|Urumqi|China
Tibet Autonomous Region|Lhasa|China
Gyeonggi Province|Suwon|South Korea
Gangwon Province South Korea|Chuncheon|South Korea
North Chungcheong|Cheongju|South Korea
South Chungcheong|Hongseong County|South Korea
North Jeolla|Jeonju|South Korea
South Jeolla|Muan County|South Korea
North Gyeongsang|Andong|South Korea
South Gyeongsang|Changwon|South Korea
Jeju Province|Jeju City|South Korea
"""
G=KnowledgeGraph("r33h_east_asia_regions",(),tuple(entity(n,seat=c,location=l) for n,c,l in (r.split("|") for r in ROWS.strip().splitlines())))
infer=G.infer
