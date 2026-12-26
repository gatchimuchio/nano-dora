# SPDX-License-Identifier: Apache-2.0
"""Regional administrative centers of Thailand, Malaysia and the Philippines."""
from mmlu_knowledge_relations import KnowledgeGraph,entity
ROWS="""
Johor|Johor Bahru|Malaysia
Kedah|Alor Setar|Malaysia
Kelantan|Kota Bharu|Malaysia
Malacca State|Malacca City|Malaysia
Negeri Sembilan|Seremban|Malaysia
Pahang|Kuantan|Malaysia
Penang State|George Town|Malaysia
Perak|Ipoh|Malaysia
Perlis|Kangar|Malaysia
Sabah|Kota Kinabalu|Malaysia
Sarawak|Kuching|Malaysia
Selangor|Shah Alam|Malaysia
Terengganu|Kuala Terengganu|Malaysia
Chiang Mai Province|Chiang Mai|Thailand
Chiang Rai Province|Chiang Rai|Thailand
Lampang Province|Lampang|Thailand
Lamphun Province|Lamphun|Thailand
Mae Hong Son Province|Mae Hong Son|Thailand
Nan Province|Nan|Thailand
Phayao Province|Phayao|Thailand
Phrae Province|Phrae|Thailand
Uttaradit Province|Uttaradit|Thailand
Sukhothai Province|Sukhothai|Thailand
Phitsanulok Province|Phitsanulok|Thailand
Khon Kaen Province|Khon Kaen|Thailand
Udon Thani Province|Udon Thani|Thailand
Nakhon Ratchasima Province|Nakhon Ratchasima|Thailand
Surin Province|Surin|Thailand
Buriram Province|Buriram|Thailand
Sisaket Province|Sisaket|Thailand
Ubon Ratchathani Province|Ubon Ratchathani|Thailand
Roi Et Province|Roi Et|Thailand
Mukdahan Province|Mukdahan|Thailand
Nakhon Phanom Province|Nakhon Phanom|Thailand
Sakon Nakhon Province|Sakon Nakhon|Thailand
Nong Khai Province|Nong Khai|Thailand
Loei Province|Loei|Thailand
Chonburi Province|Chonburi|Thailand
Rayong Province|Rayong|Thailand
Chanthaburi Province|Chanthaburi|Thailand
Trat Province|Trat|Thailand
Phuket Province|Phuket|Thailand
Krabi Province|Krabi|Thailand
Trang Province|Trang|Thailand
Songkhla Province|Songkhla|Thailand
Pattani Province|Pattani|Thailand
Yala Province|Yala|Thailand
Narathiwat Province|Narathiwat|Thailand
Surat Thani Province|Surat Thani|Thailand
Nakhon Si Thammarat Province|Nakhon Si Thammarat|Thailand
Chumphon Province|Chumphon|Thailand
Bataan Province|Balanga|Philippines
Batangas Province|Batangas City|Philippines
Bulacan|Malolos|Philippines
Cavite Province|Trece Martires|Philippines
Ilocos Norte|Laoag|Philippines
Ilocos Sur|Vigan|Philippines
La Union|San Fernando|Philippines
Pampanga|San Fernando|Philippines
Pangasinan|Lingayen|Philippines
Tarlac Province|Tarlac City|Philippines
Zambales|Iba|Philippines
Albay|Legazpi|Philippines
Camarines Norte|Daet|Philippines
Camarines Sur|Pili|Philippines
Sorsogon Province|Sorsogon City|Philippines
Bohol|Tagbilaran|Philippines
Cebu Province|Cebu City|Philippines
Siquijor Province|Siquijor|Philippines
Negros Occidental|Bacolod|Philippines
Negros Oriental|Dumaguete|Philippines
Palawan|Puerto Princesa|Philippines
"""
G=KnowledgeGraph("r33h_southeast_asia_regions",(),tuple(entity(n,seat=c,location=l) for n,c,l in (r.split("|") for r in ROWS.strip().splitlines())))
infer=G.infer
