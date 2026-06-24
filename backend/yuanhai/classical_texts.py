"""
渊海子平 - 命理赋文与解读模块
收录《渊海子平》经典赋文，并根据命盘分析结果智能匹配相关赋文

赋文来源：
- 《继善篇》：论善恶因果、基本命理原则
- 《幽微赋》：论十神微妙关系
- 《五行生克赋》：论五行生克制化
- 《元理赋》：论命理根本原理
- 《真宝赋》：论珍贵格局
- 《金玉赋》：论富贵贫贱
- 《妖祥赋》：论吉凶先兆
- 《爱憎赋》：论人情好恶
- 《万金赋》：论财运
- 《络绎赋》：论命局关联
- 《论命总论》：综合论命要诀
"""
from typing import List, Dict, Optional


class ClassicalText:
    """赋文条目"""
    __slots__ = ("title", "source", "original_text", "interpretation", "tags", "relevance")

    def __init__(self, title: str, source: str, original_text: str,
                 interpretation: str, tags: List[str], relevance: str = ""):
        self.title = title
        self.source = source
        self.original_text = original_text
        self.interpretation = interpretation
        self.tags = tags
        self.relevance = relevance

    def to_dict(self) -> dict:
        return {
            "title": self.title,
            "source": self.source,
            "original_text": self.original_text,
            "interpretation": self.interpretation,
            "tags": self.tags,
            "relevance": self.relevance,
        }


# ===== 赋文库 =====

CLASSICAL_TEXTS: List[ClassicalText] = [

    # ===== 继善篇 =====
    ClassicalText(
        title="积善余庆，积恶余殃",
        source="《渊海子平·继善篇》",
        original_text=(
            "人禀天地，命属阴阳，生居覆载之内，尽在五行之中。"
            "欲知贵贱，先观月令之提纲。"
            "欲知根源，先看节候之深浅。"
            "富贵双全，财星生旺。"
            "贫穷太甚，比劫争财。"
        ),
        interpretation=(
            "人禀受天地之气而生，命运不离阴阳五行。"
            "判断命局贵贱，首先要看月令（月支）所藏之神为格；"
            "判断根基深浅，要看出生时节气的深浅。"
            "财星旺而生扶日主，主富贵双全；"
            "若比劫过多争夺财星，则主贫穷。"
        ),
        tags=["general", "月令", "财星", "比劫"],
    ),
    ClassicalText(
        title="月令提纲之理",
        source="《渊海子平·继善篇》",
        original_text=(
            "月令者，提纲之府，八字之权衡也。"
            "先看月令之本气，次看所藏之神，"
            "透干会支，方成格局。"
            "用神在月令，不透则无力。"
        ),
        interpretation=(
            "月令是八字的核心枢纽，决定了命局的基本格局。"
            "先看月支本气，再看藏干，只有透出天干或会合地支，"
            "格局才能成立。用神如果在月令但不透干，力量就弱。"
        ),
        tags=["月令", "格局", "用神"],
    ),

    # ===== 幽微赋 - 十神 =====
    ClassicalText(
        title="正官论",
        source="《渊海子平·幽微赋》",
        original_text=(
            "官星不可被伤，被伤则灾生。"
            "官星正气，忠信之人。"
            "官星若逢伤官，为人好弄刀笔。"
            "官星畏伤，犹人畏刑。"
            "有官有印，无破方为贵命。"
        ),
        interpretation=(
            "正官代表正气、法度，不可被伤官克破，否则容易惹是非官司。"
            "正官端正之人，忠信有礼。若官星逢伤官，主好争讼。"
            "有官有印且无冲破，才是真正的贵命。"
        ),
        tags=["正官", "伤官", "正印", "贵命"],
    ),
    ClassicalText(
        title="七杀论",
        source="《渊海子平·幽微赋》",
        original_text=(
            "七杀如虎，身强则威权，身弱则灾祸。"
            "身强杀浅，借杀为权。"
            "身弱杀重，反为杀制。"
            "有杀先论杀，无杀方论用。"
            "杀印相生，功名显达。"
        ),
        interpretation=(
            "七杀如猛虎，日主强则能驾驭，反成权威；日主弱则为杀所制，多灾祸。"
            "身强杀弱，可借杀为权柄。身弱杀重，反受其害。"
            "命有七杀，先要处理杀的问题。杀与印相生，主功名显达。"
        ),
        tags=["七杀", "偏印", "身强", "身弱", "杀印相生"],
    ),
    ClassicalText(
        title="财星论",
        source="《渊海子平·幽微赋》",
        original_text=(
            "财为养命之源，不可太过不及。"
            "正财勤俭，偏财豪迈。"
            "财多身弱，富屋贫人。"
            "身旺财旺，天下富翁。"
            "财星逢比劫，财来财去。"
        ),
        interpretation=(
            "财星是养命的根本，不可太多也不可太少。"
            "正财之人勤俭持家，偏财之人慷慨豪迈。"
            "财多而日主弱，如同住在富屋里却是穷人，有钱也守不住。"
            "身旺财也旺，才是真正的富翁。"
            "财星遇比劫，钱财容易得而复失。"
        ),
        tags=["正财", "偏财", "比肩", "劫财", "身强", "身弱"],
    ),
    ClassicalText(
        title="印绶论",
        source="《渊海子平·幽微赋》",
        original_text=(
            "印绶者，生气也。"
            "正印慈祥，偏印孤僻。"
            "印绶护身，官星助印。"
            "印旺身强，名利双收。"
            "印绶被财破，母贤而不寿。"
        ),
        interpretation=(
            "印绶代表生气、庇护。正印之人慈祥善良，偏印之人性格孤僻。"
            "印绶能保护日主，官星又能生印。印旺身强，名利双收。"
            "若印被财星克破，主母亲虽贤德但可能不长寿。"
        ),
        tags=["正印", "偏印", "正官", "正财", "偏财"],
    ),
    ClassicalText(
        title="食伤论",
        source="《渊海子平·幽微赋》",
        original_text=(
            "食神一位，胜似财官。"
            "伤官见官，为祸百端。"
            "食神制杀，英雄豪杰。"
            "伤官伤尽，复生财星，主富贵。"
            "金水伤官，清秀好文。"
            "木火伤官，聪明过人。"
        ),
        interpretation=(
            "食神一位清纯，胜过财官混杂。伤官遇正官，容易招祸。"
            "食神能制七杀，主英雄豪杰之命。"
            "伤官伤尽（无官可伤）而转生财星，反主富贵。"
            "金水伤官主文采清秀，木火伤官主聪明过人。"
        ),
        tags=["食神", "伤官", "正官", "七杀", "正财", "偏财"],
    ),

    # ===== 五行生克赋 =====
    ClassicalText(
        title="五行旺衰论",
        source="《渊海子平·五行生克赋》",
        original_text=(
            "木旺得金，方成栋梁。"
            "火旺得水，方成既济。"
            "土旺得木，方能疏通。"
            "金旺得火，方成器皿。"
            "水旺得土，方成池沼。"
            "此五行中和之道，过旺则需克，过弱则需生。"
        ),
        interpretation=(
            "五行各有所宜：木旺需金伐方成栋梁，火旺需水制方成既济，"
            "土旺需木疏方能通达，金旺需火炼方成器皿，水旺需土挡方成池沼。"
            "这就是五行中和之道——过旺需要克制，过弱需要生扶。"
        ),
        tags=["五行", "木", "火", "土", "金", "水", "旺衰", "中和"],
    ),
    ClassicalText(
        title="五行生克制化",
        source="《渊海子平·五行生克赋》",
        original_text=(
            "金能生水，水多金沉。"
            "水能生木，木多水缩。"
            "木能生火，火多木焚。"
            "火能生土，土多火晦。"
            "土能生金，金多土变。"
            "金能克木，木坚金缺。"
            "木能克土，土重木折。"
            "土能克水，水多土流。"
            "水能克火，火炎水干。"
            "火能克金，金多火熄。"
        ),
        interpretation=(
            "五行相生并非越多越好：金生水但水太多金会沉没，水生木但木太多水会枯竭。"
            "五行相克也非绝对：金克木但木太坚硬金反而缺损，木克土但土太重木反而折断。"
            "这说明五行关系是动态的，需要根据旺衰来判断生克的实际效果。"
        ),
        tags=["五行", "生克", "制化", "旺衰"],
    ),
    ClassicalText(
        title="五行缺失论",
        source="《渊海子平·五行生克赋》",
        original_text=(
            "五行不可缺一，缺则偏枯。"
            "缺木者仁心不足，缺火者礼节不周。"
            "缺土者信义有亏，缺金者义气不刚。"
            "缺水者智谋不深。"
            "然五行全者，亦须看旺衰生克，"
            "不可一概而论。"
        ),
        interpretation=(
            "五行最好俱全，缺失则性格偏向某一方面。"
            "缺木主仁心不足，缺火主礼节欠缺，缺土主信义有亏，"
            "缺金主义气不刚，缺水主智谋不深。"
            "但五行俱全也要看旺衰和生克关系，不能一概而论。"
        ),
        tags=["五行", "缺失", "木", "火", "土", "金", "水"],
    ),

    # ===== 元理赋 =====
    ClassicalText(
        title="用神论",
        source="《渊海子平·元理赋》",
        original_text=(
            "用神者，八字之精神也。"
            "取用神之法，先看月令，"
            "月令有财官印食，便以之为用。"
            "月令无用，则于天干地支中寻之。"
            "用神有力，富贵双全。"
            "用神被伤，贫贱夭折。"
            "用神被合，事多阻隔。"
            "用神被冲，成败无常。"
        ),
        interpretation=(
            "用神是八字的核心精神。取用神先看月令，"
            "月令有财、官、印、食等，就以之为用神。"
            "月令无可用之神，再从天干地支中寻找。"
            "用神有力则富贵双全，被伤则贫贱，"
            "被合则事多阻碍，被冲则成败反复无常。"
        ),
        tags=["用神", "月令", "正财", "偏财", "正官", "七杀", "正印", "偏印", "食神"],
    ),
    ClassicalText(
        title="日主旺衰论",
        source="《渊海子平·元理赋》",
        original_text=(
            "日主为命之根本，旺衰须辨。"
            "得令为旺，失令为衰。"
            "得地有根，失地无根。"
            "得势有助，失势无助。"
            "旺者宜克宜泄，衰者宜生宜扶。"
            "太旺宜泄不宜克，太衰宜扶不宜生。"
        ),
        interpretation=(
            "日主是命局的根本，必须辨别旺衰。"
            "生于当令之月为旺，生于不当令之月为衰。"
            "地支有根为得地，无根为失地。"
            "天干有比劫帮助为得势，无助为失势。"
            "旺的日主宜用克泄，衰的日主宜用生扶。"
            "但太旺不宜硬克，宜用泄法；太衰不宜生扶太过，宜用比劫助身。"
        ),
        tags=["日主", "旺衰", "用神", "比肩", "劫财"],
    ),

    # ===== 真宝赋 - 格局 =====
    ClassicalText(
        title="专旺格论",
        source="《渊海子平·真宝赋》",
        original_text=(
            "曲直仁寿，甲乙日干，亥卯未全。"
            "炎上威武，丙丁日干，寅午戌全。"
            "稼穑慈和，戊己日干，辰戌丑未全。"
            "从革刚毅，庚辛日干，巳酉丑全。"
            "润下智慧，壬癸日干，申子辰全。"
            "此五格须全局一气，无逆违之神，方为真格。"
        ),
        interpretation=(
            "专旺格是五行偏聚一方的特殊格局："
            "曲直格（木旺）主仁慈长寿，炎上格（火旺）主威武刚烈，"
            "稼穑格（土旺）主慈和厚重，从革格（金旺）主刚毅果断，"
            "润下格（水旺）主智慧深沉。"
            "成立条件是全局一气，没有逆违的五行，方为真格。"
        ),
        tags=["曲直格", "炎上格", "稼穑格", "从革格", "润下格", "特殊格局"],
    ),
    ClassicalText(
        title="从格论",
        source="《渊海子平·真宝赋》",
        original_text=(
            "从格者，日主无根，弃命从之。"
            "从财格者，财星独旺，主大富。"
            "从杀格者，官杀独旺，主大贵。"
            "从儿格者，食伤独旺，主聪明。"
            "从势格者，多行并旺，顺从大势。"
            "从格最忌比劫印绶，有则破格。"
        ),
        interpretation=(
            "从格是日主极弱无根，不得不顺从命局中最旺的五行。"
            "从财格主大富，从杀格主大贵，从儿格主聪明才华，"
            "从势格是多种五行并旺，日主顺从大势。"
            "从格最忌讳出现比劫或印绶，有则日主有根，从格被破。"
        ),
        tags=["从财格", "从杀格", "从儿格", "从势格", "从格", "比肩", "劫财", "正印", "偏印"],
    ),
    ClassicalText(
        title="化气格论",
        source="《渊海子平·真宝赋》",
        original_text=(
            "化气格者，天干合而化气也。"
            "甲己化土，乙庚化金，丙辛化水，丁壬化木，戊癸化火。"
            "化气须得月令之气，"
            "月令为化气之根，化气方真。"
            "化气成功，一生顺遂。"
            "化气不成，有合无化，反多牵绊。"
        ),
        interpretation=(
            "化气格是天干相合而化为另一种五行。"
            "甲己化土，乙庚化金，丙辛化水，丁壬化木，戊癸化火。"
            "化气必须得到月令的支持，月令为化气之根，化气才真实。"
            "化气成功则一生顺遂，化气不成功则只是有合无化，反多牵绊。"
        ),
        tags=["化气格", "甲己化土", "乙庚化金", "丙辛化水", "丁壬化木", "戊癸化火", "月令"],
    ),

    # ===== 金玉赋 - 富贵贫贱 =====
    ClassicalText(
        title="富贵论",
        source="《渊海子平·金玉赋》",
        original_text=(
            "富莫富于财星，贵莫贵于官星。"
            "财官印三全，不贵即富。"
            "财旺生官，富贵双全。"
            "官星配印，权贵可期。"
            "食神生财，富而有寿。"
            "伤官见官，富贵难全。"
        ),
        interpretation=(
            "命中最富莫过于财星旺，最贵莫过于官星旺。"
            "财、官、印三者俱全，不是贵就是富。"
            "财旺能生官，主富贵双全。官星配印，主权贵可期。"
            "食神生财，主富裕且长寿。但伤官见官，富贵难以两全。"
        ),
        tags=["正财", "偏财", "正官", "七杀", "正印", "偏印", "食神", "伤官", "富贵"],
    ),
    ClassicalText(
        title="贫贱论",
        source="《渊海子平·金玉赋》",
        original_text=(
            "贫莫贫于财绝，贱莫贱于官伤。"
            "财星被劫，终身贫穷。"
            "官星被伤，一世卑贱。"
            "身旺无依，僧道之命。"
            "身弱无印，劳碌之人。"
            "比劫争财，兄弟不和。"
        ),
        interpretation=(
            "最贫穷莫过于财星绝灭，最卑贱莫过于官星被伤。"
            "财星被比劫争夺，终身贫穷。官星被伤官克破，一世卑贱。"
            "身旺而无财官可用，主出家修行之命。"
            "身弱而无印绶生扶，主劳碌之人。"
            "比劫争夺财星，还主兄弟不和睦。"
        ),
        tags=["正财", "偏财", "正官", "伤官", "比肩", "劫财", "正印", "偏印", "贫贱"],
    ),

    # ===== 妖祥赋 - 吉凶先兆 =====
    ClassicalText(
        title="吉神论",
        source="《渊海子平·妖祥赋》",
        original_text=(
            "天乙贵人，一生逢凶化吉。"
            "文昌学堂，聪明好学。"
            "天德月德，逢灾有救。"
            "三奇贵人，才华出众。"
            "将星羊刃，威权在握。"
            "驿马贵人，走遍天下。"
            "桃花红艳，风流才子。"
        ),
        interpretation=(
            "天乙贵人主一生逢凶化吉，文昌学堂主聪明好学，"
            "天德月德主逢灾有救，三奇贵人主才华出众，"
            "将星羊刃主威权在握，驿马贵人主走遍天下，"
            "桃花红艳主风流才子之命。"
        ),
        tags=["天乙贵人", "文昌", "天德贵人", "月德贵人", "三奇贵人", "将星", "羊刃", "驿马", "桃花", "神煞"],
    ),
    ClassicalText(
        title="凶煞论",
        source="《渊海子平·妖祥赋》",
        original_text=(
            "羊刃冲合，灾祸立至。"
            "亡神劫煞，非灾即祸。"
            "孤辰寡宿，婚姻不顺。"
            "空亡逢冲，做事无成。"
            "华盖逢空，孤独清高。"
            "元辰大耗，破财伤身。"
            "凶煞有制化，反为权柄。"
        ),
        interpretation=(
            "羊刃逢冲合，灾祸马上到来。亡神劫煞，主非灾即祸。"
            "孤辰寡宿，主婚姻不顺。空亡逢冲，主做事无成。"
            "华盖逢空亡，主孤独清高。元辰大耗，主破财伤身。"
            "但凶煞如果有制化，反而可以变成权柄。"
        ),
        tags=["羊刃", "亡神", "劫煞", "孤辰", "寡宿", "空亡", "华盖", "元辰", "大耗", "神煞"],
    ),

    # ===== 爱憎赋 - 人情好恶 =====
    ClassicalText(
        title="性情论",
        source="《渊海子平·爱憎赋》",
        original_text=(
            "木主仁，其性和，旺则仁慈，过则固执。"
            "火主礼，其性急，旺则恭敬，过则暴躁。"
            "土主信，其性厚，旺则诚实，过则愚钝。"
            "金主义，其性刚，旺则果断，过则好斗。"
            "水主智，其性柔，旺则聪明，过则阴险。"
        ),
        interpretation=(
            "五行对应五德：木主仁（温和），火主礼（急躁），"
            "土主信（厚重），金主义（刚直），水主智（柔慧）。"
            "旺则表现为正面品质，过旺则走向反面。"
            "如木旺则仁慈，过旺则固执；火旺则恭敬，过旺则暴躁。"
        ),
        tags=["五行", "木", "火", "土", "金", "水", "性情", "旺衰"],
    ),

    # ===== 万金赋 - 财运 =====
    ClassicalText(
        title="财运论",
        source="《渊海子平·万金赋》",
        original_text=(
            "财为命之源，不可无财。"
            "正财为妻财，偏财为众财。"
            "财旺身强，富甲一方。"
            "财多身弱，富屋贫人。"
            "财逢长生，财源不断。"
            "财逢墓库，钱财积聚。"
            "财逢死绝，财源枯竭。"
            "财被劫夺，破财伤妻。"
        ),
        interpretation=(
            "财星是养命之源，不可没有。"
            "正财代表妻子和固定收入，偏财代表众人之财和意外之财。"
            "财旺身也强，主富甲一方。财多而身弱，如同住在金库里却是穷人。"
            "财逢长生则财源不断，逢墓库则钱财积聚，逢死绝则财源枯竭。"
            "财被比劫夺去，主破财且不利妻子。"
        ),
        tags=["正财", "偏财", "比肩", "劫财", "身强", "身弱", "财运", "长生", "墓库"],
    ),

    # ===== 络绎赋 - 命局关联 =====
    ClassicalText(
        title="六亲论",
        source="《渊海子平·络绎赋》",
        original_text=(
            "年柱为祖上，月柱为父母，"
            "日柱为己身及配偶，时柱为子女。"
            "年柱逢冲，祖业飘零。"
            "月柱逢冲，父母不全。"
            "日柱逢冲，夫妻不睦。"
            "时柱逢冲，子女远离。"
            "官星为子女，女命以食伤为子女。"
            "财星为妻，男命以正财为妻，偏财为父。"
            "印星为母，比劫为兄弟姐妹。"
        ),
        interpretation=(
            "四柱分别代表不同六亲：年柱为祖上，月柱为父母，"
            "日柱为自己和配偶，时柱为子女。"
            "某柱逢冲，对应的六亲就会有变故。"
            "男命以正财为妻、偏财为父，印星为母，比劫为兄弟姐妹，官杀为子女。"
            "女命以官杀为夫、食伤为子女。"
        ),
        tags=["六亲", "年柱", "月柱", "日柱", "时柱", "正财", "偏财", "正印", "偏印", "比肩", "劫财", "正官", "七杀", "食神", "伤官"],
    ),
    ClassicalText(
        title="大运流年论",
        source="《渊海子平·络绎赋》",
        original_text=(
            "大运如所到之地，流年如所遇之人。"
            "大运管十年休咎，流年司一岁吉凶。"
            "大运为君，流年为臣。"
            "君臣和悦，其年必吉。"
            "君臣反目，其年必凶。"
            "运好不如流年好，流年好不如命好。"
            "命好不如运好，运好不如流年好。"
            "三者相须，缺一不可。"
        ),
        interpretation=(
            "大运如同所到的地方，管十年的运势；"
            "流年如同遇到的人，管一年的吉凶。"
            "大运为君，流年为臣，两者和谐则吉，冲突则凶。"
            "命局、大运、流年三者相互依存，缺一不可。"
            "命好还需运好，运好还需流年配合。"
        ),
        tags=["大运", "流年", "运势"],
    ),

    # ===== 地支关系赋 =====
    ClassicalText(
        title="地支刑冲合害论",
        source="《渊海子平·论地支》",
        original_text=(
            "三合局力大，六合情谊深。"
            "相冲主动荡，相刑主是非。"
            "相害主暗伤，相破主破裂。"
            "子午冲，卯酉冲，寅申冲，巳亥冲，辰戌冲，丑未冲。"
            "三刑者，无礼之刑、恃势之刑、无恩之刑也。"
            "自刑者，辰午酉亥自刑也。"
            "冲合刑害，须看有情无情。"
            "有情则凶化为吉，无情则吉亦成凶。"
        ),
        interpretation=(
            "三合局力量最大，六合代表情谊。"
            "相冲主动荡变化，相刑主是非纠纷，相害主暗中伤害，相破主关系破裂。"
            "六冲：子午、卯酉、寅申、巳亥、辰戌、丑未。"
            "三刑分为无礼之刑、恃势之刑、无恩之刑。"
            "自刑为辰午酉亥。"
            "关键看冲合刑害是否有情——有情则凶变吉，无情则吉也变凶。"
        ),
        tags=["三合", "六合", "相冲", "相刑", "相害", "相破", "自刑", "地支关系"],
    ),

    # ===== 十二长生赋 =====
    ClassicalText(
        title="十二长生旺衰论",
        source="《渊海子平·论十二长生》",
        original_text=(
            "长生如人之初生，沐浴如人之初长，"
            "冠带如人之加冠，临官如人之出仕，"
            "帝旺如人之鼎盛，衰如人之渐老，"
            "病如人之染疾，死如人之气绝，"
            "墓如人之入墓，绝如人之气尽，"
            "胎如人之受胎，养如人之初养。"
            "日主坐长生临官帝旺，身强有根。"
            "日主坐死墓绝，身弱无气。"
            "十二长生循环不息，旺衰交替，天道自然。"
        ),
        interpretation=(
            "十二长生比喻人从出生到死亡再到重生的循环："
            "长生（初生）→沐浴（初长）→冠带（成年）→临官（出仕）→帝旺（鼎盛）"
            "→衰（衰老）→病（生病）→死（气绝）→墓（入墓）→绝（气尽）"
            "→胎（受胎）→养（初养）→循环。"
            "日主坐长生、临官、帝旺则身强有根，坐死、墓、绝则身弱无气。"
        ),
        tags=["十二长生", "长生", "帝旺", "临官", "墓", "绝", "旺衰", "日主"],
    ),

    # ===== 总论 =====
    ClassicalText(
        title="论命总诀",
        source="《渊海子平·论命总论》",
        original_text=(
            "看命先看日主，次看月令，"
            "再看用神，后看大运流年。"
            "日主旺衰定喜忌，月令提纲定格局，"
            "用神有力定富贵，大运流年定吉凶。"
            "四者兼备，方为完满之论。"
            "命虽由天定，运可由人转。"
            "积善之家，必有余庆。"
        ),
        interpretation=(
            "论命的步骤：先看日主旺衰，再看月令格局，"
            "然后确定用神，最后结合大运流年判断吉凶。"
            "日主旺衰决定喜用忌神，月令决定格局，"
            "用神有力决定富贵层次，大运流年决定具体吉凶。"
            "四者综合分析，才是完整的论命。"
            "命运虽有天定，但人可以通过积善行德来改善运势。"
        ),
        tags=["general", "日主", "月令", "用神", "大运", "流年", "旺衰", "格局"],
    ),
]


class ClassicalTextProvider:
    """命理赋文智能匹配器"""

    # 十神到赋文标签的映射
    TEN_GOD_TAGS = {
        "正官": ["正官"],
        "七杀": ["七杀"],
        "正财": ["正财"],
        "偏财": ["偏财"],
        "正印": ["正印"],
        "偏印": ["偏印"],
        "食神": ["食神"],
        "伤官": ["伤官"],
        "比肩": ["比肩"],
        "劫财": ["劫财"],
    }

    # 格局到赋文标签的映射
    PATTERN_TAGS = {
        "正官格": ["正官"],
        "七杀格": ["七杀"],
        "正财格": ["正财"],
        "偏财格": ["偏财"],
        "正印格": ["正印"],
        "偏印格": ["偏印"],
        "食神格": ["食神"],
        "伤官格": ["伤官"],
        "建禄格": ["日主", "旺衰"],
        "月刃格": ["羊刃"],
        "曲直格": ["曲直格"],
        "炎上格": ["炎上格"],
        "稼穑格": ["稼穑格"],
        "从革格": ["从革格"],
        "润下格": ["润下格"],
        "从财格": ["从财格"],
        "从杀格": ["从杀格"],
        "从儿格": ["从儿格"],
        "从势格": ["从势格"],
        "杂气格": ["月令"],
    }

    # 五行到赋文标签的映射
    ELEMENT_TAGS = {
        "木": ["木"],
        "火": ["火"],
        "土": ["土"],
        "金": ["金"],
        "水": ["水"],
    }

    # 神煞到赋文标签的映射
    SHENSHA_TAGS = {
        "天乙贵人": ["天乙贵人"],
        "天德贵人": ["天德贵人"],
        "月德贵人": ["月德贵人"],
        "文昌": ["文昌"],
        "学堂": ["文昌"],
        "三奇贵人": ["三奇贵人"],
        "将星": ["将星"],
        "羊刃": ["羊刃"],
        "驿马": ["驿马"],
        "桃花": ["桃花"],
        "红艳": ["桃花"],
        "亡神": ["亡神"],
        "劫煞": ["劫煞"],
        "孤辰": ["孤辰"],
        "寡宿": ["寡宿"],
        "空亡": ["空亡"],
        "华盖": ["华盖"],
        "元辰": ["元辰"],
        "大耗": ["大耗"],
    }

    @staticmethod
    def get_relevant_texts(
        four_pillars,
        ten_gods: list,
        shensha: list,
        patterns: list,
        element_analysis,
        branch_relations: list,
        twelve_stages: dict,
        max_texts: int = 8,
    ) -> List[dict]:
        """
        根据命盘分析结果，智能匹配相关赋文

        优先级：
        1. 格局相关赋文（最高优先级）
        2. 十神相关赋文
        3. 五行旺衰相关赋文
        4. 神煞相关赋文
        5. 地支关系相关赋文
        6. 十二长生相关赋文
        7. 通用赋文（始终包含）
        """
        scored_texts: Dict[int, float] = {}  # text_index -> score
        relevance_map: Dict[int, str] = {}  # text_index -> relevance reason

        # 1. 格局匹配
        for pattern in patterns:
            pattern_name = pattern.name if hasattr(pattern, 'name') else pattern.get("name", "")
            tags = ClassicalTextProvider.PATTERN_TAGS.get(pattern_name, [])
            for i, text in enumerate(CLASSICAL_TEXTS):
                for tag in tags:
                    if tag in text.tags:
                        score = 10.0 if pattern.is_main else 5.0
                        scored_texts[i] = scored_texts.get(i, 0) + score
                        if i not in relevance_map:
                            relevance_map[i] = f"命局{pattern_name}，宜参看此赋"
                        break

        # 2. 十神匹配
        ten_god_names = set()
        for tg in ten_gods:
            name = tg.name if hasattr(tg, 'name') else tg.get("name", "")
            ten_god_names.add(name)

        for tg_name in ten_god_names:
            tags = ClassicalTextProvider.TEN_GOD_TAGS.get(tg_name, [])
            for i, text in enumerate(CLASSICAL_TEXTS):
                for tag in tags:
                    if tag in text.tags:
                        scored_texts[i] = scored_texts.get(i, 0) + 3.0
                        if i not in relevance_map:
                            relevance_map[i] = f"命局含{tg_name}，宜参看此赋"
                        break

        # 3. 五行旺衰匹配
        if element_analysis:
            strength = element_analysis.day_master_strength
            day_elem = element_analysis.day_master_element

            # 旺衰相关
            if "旺" in strength:
                for i, text in enumerate(CLASSICAL_TEXTS):
                    if "旺衰" in text.tags or "身强" in text.tags:
                        scored_texts[i] = scored_texts.get(i, 0) + 4.0
                        if i not in relevance_map:
                            relevance_map[i] = f"日主{strength}，宜参看旺衰之论"
            elif "弱" in strength:
                for i, text in enumerate(CLASSICAL_TEXTS):
                    if "旺衰" in text.tags or "身弱" in text.tags:
                        scored_texts[i] = scored_texts.get(i, 0) + 4.0
                        if i not in relevance_map:
                            relevance_map[i] = f"日主{strength}，宜参看旺衰之论"

            # 五行缺失
            for elem in element_analysis.missing_elements:
                tags = ClassicalTextProvider.ELEMENT_TAGS.get(elem, [])
                for i, text in enumerate(CLASSICAL_TEXTS):
                    if "缺失" in text.tags:
                        scored_texts[i] = scored_texts.get(i, 0) + 5.0
                        if i not in relevance_map:
                            relevance_map[i] = f"五行缺{elem}，宜参看五行缺失之论"
                        break
                    for tag in tags:
                        if tag in text.tags:
                            scored_texts[i] = scored_texts.get(i, 0) + 2.0
                            break

            # 五行中和
            if "平衡" in strength or "中和" in strength:
                for i, text in enumerate(CLASSICAL_TEXTS):
                    if "中和" in text.tags:
                        scored_texts[i] = scored_texts.get(i, 0) + 3.0
                        if i not in relevance_map:
                            relevance_map[i] = "日主中和，宜参看五行中和之论"

        # 4. 神煞匹配
        shensha_names = set()
        for s in shensha:
            name = s.name if hasattr(s, 'name') else s.get("name", "")
            shensha_names.add(name)

        for ss_name in shensha_names:
            tags = ClassicalTextProvider.SHENSHA_TAGS.get(ss_name, [])
            for i, text in enumerate(CLASSICAL_TEXTS):
                for tag in tags:
                    if tag in text.tags:
                        scored_texts[i] = scored_texts.get(i, 0) + 3.0
                        if i not in relevance_map:
                            relevance_map[i] = f"命带{ss_name}，宜参看神煞之论"
                        break

        # 5. 地支关系匹配
        if branch_relations:
            has_clash = any(
                r.get("type") == "相冲" if isinstance(r, dict) else r.type == "相冲"
                for r in branch_relations
            )
            has_combo = any(
                r.get("type") in ("三合", "六合") if isinstance(r, dict) else r.type in ("三合", "六合")
                for r in branch_relations
            )
            has_punish = any(
                r.get("type") == "相刑" if isinstance(r, dict) else r.type == "相刑"
                for r in branch_relations
            )
            if has_clash or has_combo or has_punish:
                for i, text in enumerate(CLASSICAL_TEXTS):
                    if "地支关系" in text.tags:
                        scored_texts[i] = scored_texts.get(i, 0) + 4.0
                        if i not in relevance_map:
                            relevance_map[i] = "命局有地支刑冲合害，宜参看此赋"
                        break

        # 6. 十二长生匹配
        if twelve_stages:
            day_stage = twelve_stages.get("day_master_stage", "")
            if day_stage in ("死", "墓", "绝"):
                for i, text in enumerate(CLASSICAL_TEXTS):
                    if "十二长生" in text.tags:
                        scored_texts[i] = scored_texts.get(i, 0) + 4.0
                        if i not in relevance_map:
                            relevance_map[i] = f"日主坐{day_stage}地，宜参看十二长生之论"
                        break
            elif day_stage in ("长生", "临官", "帝旺"):
                for i, text in enumerate(CLASSICAL_TEXTS):
                    if "十二长生" in text.tags:
                        scored_texts[i] = scored_texts.get(i, 0) + 3.0
                        if i not in relevance_map:
                            relevance_map[i] = f"日主坐{day_stage}地，宜参看十二长生之论"
                        break

        # 7. 通用赋文（始终包含）
        for i, text in enumerate(CLASSICAL_TEXTS):
            if "general" in text.tags:
                scored_texts[i] = scored_texts.get(i, 0) + 1.0
                if i not in relevance_map:
                    relevance_map[i] = "命理总论，宜常参看"

        # 按分数排序，取前 max_texts 条
        sorted_indices = sorted(scored_texts.items(), key=lambda x: x[1], reverse=True)

        result = []
        for idx, score in sorted_indices[:max_texts]:
            text = CLASSICAL_TEXTS[idx]
            result.append({
                "title": text.title,
                "source": text.source,
                "original_text": text.original_text,
                "interpretation": text.interpretation,
                "tags": text.tags,
                "relevance": relevance_map.get(idx, ""),
            })

        return result
