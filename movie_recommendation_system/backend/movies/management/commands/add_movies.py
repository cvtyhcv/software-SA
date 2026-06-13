#!/usr/bin/env python
"""
添加电影数据的管理命令
"""
import os
import json
import uuid
from django.core.management.base import BaseCommand, CommandError
from movies.models import Movie

class Command(BaseCommand):
    help = '添加电影数据'
    
    def handle(self, *args, **options):
        # 示例电影数据
        movies_data = [
            {
                "title": "肖申克的救赎",
                "synopsis": "20世纪40年代末，小有成就的青年银行家安迪因涉嫌杀害妻子及她的情人而锒铛入狱。在这座名为肖申克的监狱内，希望似乎虚无缥缈，终身监禁的惩罚无疑注定了安迪接下来灰暗绝望的人生。未过多久，安迪尝试接近囚犯中颇有声望的瑞德，请求对方帮自己搞来小锤子。以此为契机，二人逐渐熟稔，安迪也仿佛在鱼龙混杂、罪恶横生的监狱内找到属于自己的求生之道。他利用自身的专业知识，帮助监狱管理层逃税、洗黑钱，同时凭借与瑞德的交往在犯人中间也渐渐受到礼遇。表面看来，他已如瑞德那样对那堵高墙从憎恨转为处之泰然，但是对自由的渴望仍促使他朝着心中的希望和目标前进。而关于其罪行的真相，似乎更使这一切朝前推进了一步……",
                "release_year": 1994,
                "director": "弗兰克·德拉邦特",
                "actors": ["蒂姆·罗宾斯", "摩根·弗里曼", "鲍勃·冈顿"],
                "genres": ["剧情", "犯罪"],
                "duration": 142,
                "country": "美国",
                "language": "英语",
                "average_rating": 9.7,
                "rating_count": 2500000,
                "poster_url": "https://img9.doubanio.com/view/photo/s_ratio_poster/public/p480747492.webp",
                "trailer_url": "https://www.youtube.com/watch?v=6hB3S9bIaco",
                "copyright_status": "valid"
            },
            {
                "title": "霸王别姬",
                "synopsis": "段小楼与程蝶衣是一对师兄弟，两人合演的《霸王别姬》誉满京城，程蝶衣对段小楼的感情超越了兄弟之情。段小楼娶妓女菊仙为妻，程蝶衣认定菊仙是第三者，三人围绕一出《霸王别姬》生出的爱恨情仇战开始随着时代风云的变迁不断升级，终酿成悲剧。",
                "release_year": 1993,
                "director": "陈凯歌",
                "actors": ["张国荣", "张丰毅", "巩俐"],
                "genres": ["剧情", "爱情", "同性"],
                "duration": 171,
                "country": "中国大陆",
                "language": "汉语普通话",
                "average_rating": 9.6,
                "rating_count": 2000000,
                "poster_url": "https://img2.doubanio.com/view/photo/s_ratio_poster/public/p2561716440.webp",
                "trailer_url": "https://www.youtube.com/watch?v=XmSdTa9kaiQ",
                "copyright_status": "valid"
            },
            {
                "title": "阿甘正传",
                "synopsis": "阿甘是个智商只有75的低能儿。在学校里为了躲避别的孩子的欺侮，听从一个朋友珍妮的话而开始“跑”。他跑着躲避别人的捉弄，跑过了儿时同学的歧视、跑过了大学的橄榄球场、跑过了炮火纷飞的越战泥潭、跑过了乒乓外交的战场、跑遍了全美国，并且最终跑到了人生成功和幸福的终点。",
                "release_year": 1994,
                "director": "罗伯特·泽米吉斯",
                "actors": ["汤姆·汉克斯", "罗宾·怀特", "加里·西尼斯"],
                "genres": ["剧情", "爱情"],
                "duration": 142,
                "country": "美国",
                "language": "英语",
                "average_rating": 9.5,
                "rating_count": 1800000,
                "poster_url": "https://img1.doubanio.com/view/photo/s_ratio_poster/public/p2372307693.webp",
                "trailer_url": "https://www.youtube.com/watch?v=uPIEn0M8su0",
                "copyright_status": "valid"
            },
            {
                "title": "泰坦尼克号",
                "synopsis": "1912年4月10日，号称 “世界工业史上的奇迹”的豪华客轮泰坦尼克号开始了自己的处女航，从英国的南安普顿出发驶往美国纽约。富家少女罗丝与母亲及未婚夫卡尔坐上了头等舱；另一边，放荡不羁的少年画家杰克也在码头的一场赌博中赢得了下等舱的船票。罗丝厌倦了上流社会虚伪的生活，不愿嫁给卡尔，打算投海自尽，被杰克救起。很快，美丽活泼的罗丝与英俊开朗的杰克相爱，杰克带罗丝参加下等舱的舞会、为她画像，二人的感情逐渐升温。1912年4月14日，星期天晚上，一个风平浪静的夜晚。泰坦尼克号撞上了冰山，“永不沉没的”泰坦尼克号面临沉船的命运，罗丝和杰克刚萌芽的爱情也将经历生死的考验。",
                "release_year": 1997,
                "director": "詹姆斯·卡梅隆",
                "actors": ["莱昂纳多·迪卡普里奥", "凯特·温丝莱特", "比利·赞恩"],
                "genres": ["剧情", "爱情", "灾难"],
                "duration": 194,
                "country": "美国",
                "language": "英语",
                "average_rating": 9.5,
                "rating_count": 1700000,
                "poster_url": "https://img9.doubanio.com/view/photo/s_ratio_poster/public/p511118051.webp",
                "trailer_url": "https://www.youtube.com/watch?v=2e-eXJ6HgkQ",
                "copyright_status": "valid"
            },
            {
                "title": "这个杀手不太冷",
                "synopsis": "里昂是名孤独的职业杀手，受人雇佣。一天，邻居家小姑娘马蒂尔达敲开他的房门，要求在他那里暂避杀身之祸。原来邻居家的主人是警方缉毒组的眼线，只因贪污了一小包毒品而遭恶警杀害全家的惩罚。马蒂尔达得到里昂的留救，幸免于难，并留在里昂那里。里昂教小女孩使枪，她教里昂法文，两人关系日趋亲密，相处融洽。女孩想着去报仇，反倒被抓，里昂及时赶到，将女孩救回。混杂着哀怨情仇的正邪之战渐次升级，更大的冲突在所难免……",
                "release_year": 1994,
                "director": "吕克·贝松",
                "actors": ["让·雷诺", "娜塔莉·波特曼", "加里·奥德曼"],
                "genres": ["剧情", "动作", "犯罪"],
                "duration": 110,
                "country": "法国",
                "language": "英语",
                "average_rating": 9.4,
                "rating_count": 1600000,
                "poster_url": "https://img3.doubanio.com/view/photo/s_ratio_poster/public/p513344864.webp",
                "trailer_url": "https://www.youtube.com/watch?v=K34055h_640",
                "copyright_status": "valid"
            },
            {
                "title": "美丽人生",
                "synopsis": "犹太青年圭多邂逅了美丽的女教师多拉，他彬彬有礼的向多拉鞠躬：“早安！公主！”。历经诸多令人啼笑皆非的周折后，天遂人愿，两人幸福美满的生活在一起。然而好景不长，法西斯政权下，圭多和儿子被强行送往犹太人集中营。多拉虽没有犹太血统，毅然同行，与丈夫儿子分开关押在一个集中营里。聪明乐天的圭多哄骗儿子这只是一场游戏，奖品就是一辆大坦克，儿子快乐、天真的生活在纳粹的阴霾之中。尽管集中营的生活艰苦寂寞，圭多仍然带给他人很多快乐，他还趁机在纳粹的广播里问候妻子：“早安！公主！”法西斯政权即将倾覆，纳粹的集中营很快就要接受最后的清理，圭多编给儿子的游戏该怎么结束？他们一家能否平安的度过这黑暗的年代呢？",
                "release_year": 1997,
                "director": "罗伯托·贝尼尼",
                "actors": ["罗伯托·贝尼尼", "尼可莱塔·布拉斯基", "乔治·坎塔里尼"],
                "genres": ["剧情", "喜剧", "战争"],
                "duration": 116,
                "country": "意大利",
                "language": "意大利语",
                "average_rating": 9.5,
                "rating_count": 1500000,
                "poster_url": "https://img1.doubanio.com/view/photo/s_ratio_poster/public/p2578474613.webp",
                "trailer_url": "https://www.youtube.com/watch?v=KQUrW2Cj98g",
                "copyright_status": "valid"
            },
            {
                "title": "千与千寻",
                "synopsis": "10岁的少女千寻与父母一起从都市搬家到了乡下。没想到在搬家的途中，一家人发生了意外。他们进入了汤屋老板魔女控制的奇特世界——在那里不劳动的人将会被变成动物。千寻的爸爸妈妈因贪吃变成了猪，千寻为了救爸爸妈妈经历了很多磨难，在期间她遇见了白龙，一个既聪明又冷酷的少年，在经历了很多事情之后，千寻最后救出了爸爸妈妈，拯救了白龙。",
                "release_year": 2001,
                "director": "宫崎骏",
                "actors": ["柊瑠美", "入野自由", "夏木真理"],
                "genres": ["剧情", "动画", "奇幻"],
                "duration": 125,
                "country": "日本",
                "language": "日语",
                "average_rating": 9.4,
                "rating_count": 1400000,
                "poster_url": "https://img9.doubanio.com/view/photo/s_ratio_poster/public/p2557573348.webp",
                "trailer_url": "https://www.youtube.com/watch?v=ByXuk9QqQkk",
                "copyright_status": "valid"
            },
            {
                "title": "星际穿越",
                "synopsis": "近未来的地球黄沙遍野，小麦、秋葵等基础农作物相继因枯萎病灭绝，人类不再像从前那样仰望星空，放纵想象力和灵感的迸发，而是每日在沙尘暴的肆虐下倒数着所剩不多的光景。在家务农的前NASA宇航员库珀接连在女儿墨菲的书房发现奇怪的重力场现象，随即得知在某个未知区域内前NASA成员仍秘密进行一个拯救人类的计划。多年以前土星附近出现神秘虫洞，NASA借机将数名宇航员派遣到遥远的星系寻找适合居住的星球。在布兰德教授的劝说下，库珀忍痛告别了女儿，和其他三名专家教授女儿艾米莉亚·布兰德、罗米利、多伊尔搭乘宇宙飞船前往目前已知的最有希望的三颗星球考察。他们穿越遥远的星系银河，感受了一小时七年光阴的沧海桑田，窥见了未知星球和黑洞的壮伟与神秘。在浩瀚宇宙的绝望而孤独角落，总有一份超越了时空的笃定情怀将他们紧紧相连……",
                "release_year": 2014,
                "director": "克里斯托弗·诺兰",
                "actors": ["马修·麦康纳", "安妮·海瑟薇", "杰西卡·查斯坦"],
                "genres": ["科幻", "冒险"],
                "duration": 169,
                "country": "美国",
                "language": "英语",
                "average_rating": 9.3,
                "rating_count": 1300000,
                "poster_url": "https://img3.doubanio.com/view/photo/s_ratio_poster/public/p2172300783.webp",
                "trailer_url": "https://www.youtube.com/watch?v=zSWdZVtXT7E",
                "copyright_status": "valid"
            },
            {
                "title": "盗梦空间",
                "synopsis": "道姆·柯布与同事阿瑟和纳什在一次针对日本能源大亨齐藤的盗梦行动中失败，反被齐藤利用。齐藤威逼利诱因遭通缉而流亡海外的柯布帮他拆分他竞争对手的公司，采取极端措施在其唯一继承人罗伯特·费希尔的深层潜意识中种下放弃家族公司、自立门户的想法。为了重返美国，柯布偷偷求助于岳父迈尔斯，吸收了年轻的梦境设计师艾里阿德妮、梦境演员艾姆斯和药剂师约瑟夫加入行动。在一层层递进的梦境中，柯布不仅要对付费希尔潜意识的本能反抗，还必须直面已逝妻子梅尔的处处破坏，实际情况远比预想危险得多……",
                "release_year": 2010,
                "director": "克里斯托弗·诺兰",
                "actors": ["莱昂纳多·迪卡普里奥", "约瑟夫·高登-莱维特", "艾伦·佩吉"],
                "genres": ["剧情", "科幻", "悬疑"],
                "duration": 148,
                "country": "美国",
                "language": "英语",
                "average_rating": 9.3,
                "rating_count": 1200000,
                "poster_url": "https://img9.doubanio.com/view/photo/s_ratio_poster/public/p518672751.webp",
                "trailer_url": "https://www.youtube.com/watch?v=YoHD9XEInc0",
                "copyright_status": "valid"
            },
            {
                "title": "忠犬八公的故事",
                "synopsis": "八公是一条谜一样的犬，因为没有人知道它从哪里来。教授帕克在小镇的火车站拣到一只走失的小狗，冥冥中似乎注定小狗和帕克教授有着某种缘分，帕克一抱起这只小狗就再也放不下来，最终，帕克对小狗八公的疼爱感化了起初极力反对养狗的妻子卡特。八公在帕克的呵护下慢慢长大，帕克上班时八公会一直把他送到车站，下班时八公也会早早便爬在车站等候，八公的忠诚让小镇的人家对它更加疼爱。有一天，八公在帕克要上班时表现异常，居然玩起了以往从来不会的捡球游戏，八公的表现让帕克非常满意，可是就是在那天，帕克因病去世。帕克的妻子、女儿安迪及女婿迈克尔怀着无比沉痛的心情埋葬了帕克，可是不明就里的八公却依然每天傍晚五点准时守候在小站的门前，等待着主人归来……",
                "release_year": 2009,
                "director": "莱塞·霍尔斯道姆",
                "actors": ["理查·基尔", "萨拉·罗默尔", "琼·艾伦"],
                "genres": ["剧情"],
                "duration": 93,
                "country": "美国",
                "language": "英语",
                "average_rating": 9.4,
                "rating_count": 1100000,
                "poster_url": "https://img1.doubanio.com/view/photo/s_ratio_poster/public/p457760035.webp",
                "trailer_url": "https://www.youtube.com/watch?v=mkIE0M3nXsU",
                "copyright_status": "valid"
            },
            {
                "title": "三傻大闹宝莱坞",
                "synopsis": "法兰、拉杜与兰乔是皇家工程学院的学生，三人共居一室，结为好友。在以严格著称的学院里，兰乔是个非常与众不同的学生，他不死记硬背，甚至还公然顶撞校长“病毒”，质疑他的教学方法。他不仅鼓动法兰与拉杜去勇敢追寻理想，还劝说校长的二女儿碧雅离开满眼铜臭的未婚夫。兰乔的特立独行引起了模范学生“消音器”的不满，他约定十年后再与兰乔一决高下，看哪种生活方式更能取得成功。",
                "release_year": 2009,
                "director": "拉库马·希拉尼",
                "actors": ["阿米尔·汗", "卡琳娜·卡普尔", "马达范"],
                "genres": ["剧情", "喜剧", "爱情"],
                "duration": 171,
                "country": "印度",
                "language": "印地语",
                "average_rating": 9.2,
                "rating_count": 1000000,
                "poster_url": "https://img3.doubanio.com/view/photo/s_ratio_poster/public/p579729551.webp",
                "trailer_url": "https://www.youtube.com/watch?v=xvszmNXdM4w",
                "copyright_status": "valid"
            },
            {
                "title": "楚门的世界",
                "synopsis": "楚门是一个平凡得不能再平凡的人，除了一些有些稀奇的经历之外——初恋女友突然失踪、溺水身亡的父亲忽然似乎又出现在眼前，他和绝大多数30多岁的美国男人绝无异样。这令他倍感失落。他也曾试过离开自己生活了多年的地方，但总因种种理由而不能成行。直到有一天，他忽然发觉自己似乎一直在被人跟踪，无论他走到哪里，干什么事情。这种感觉愈来愈强烈。楚门决定不惜一切代价逃离这个他生活了30多年的地方，去寻找他的初恋女友。但他却发现自己怎样也逃不出去。真相其实很残忍。",
                "release_year": 1998,
                "director": "彼得·威尔",
                "actors": ["金·凯瑞", "劳拉·琳妮", "艾德·哈里斯"],
                "genres": ["剧情", "科幻"],
                "duration": 103,
                "country": "美国",
                "language": "英语",
                "average_rating": 9.3,
                "rating_count": 900000,
                "poster_url": "https://img9.doubanio.com/view/photo/s_ratio_poster/public/p2561716440.webp",
                "trailer_url": "https://www.youtube.com/watch?v=luZ4bR1FCVQ",
                "copyright_status": "valid"
            }
        ]
        
        # 批量创建电影
        movies_created = 0
        movies_updated = 0
        for movie_data in movies_data:
            try:
                # 检查电影是否已存在
                existing_movie = Movie.objects.filter(title=movie_data["title"], release_year=movie_data["release_year"]).first()
                if not existing_movie:
                    movie = Movie(**movie_data)
                    movie.save()
                    movies_created += 1
                    self.stdout.write(self.style.SUCCESS(f'添加电影: {movie.title}'))
                else:
                    # 更新已存在电影的poster_url字段
                    existing_movie.poster_url = movie_data["poster_url"]
                    existing_movie.save()
                    movies_updated += 1
                    self.stdout.write(self.style.SUCCESS(f'更新电影海报: {existing_movie.title}'))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'添加/更新电影失败 {movie_data["title"]}: {str(e)}'))
        
        self.stdout.write(self.style.SUCCESS(f'共添加了 {movies_created} 部电影，更新了 {movies_updated} 部电影的海报URL'))
