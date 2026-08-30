from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import Any

from maibot_sdk import Command, MaiBotPlugin

PLUGIN_DIR = Path(__file__).resolve().parent
STATE_FILE = PLUGIN_DIR / "state.json"

STORIES: dict[str, dict[str, Any]] = {
    "school": {
        "title": "放学后的旧活动室",
        "description": "雨天、社团申请表和嘴硬的搭档。",
        "start": "school_start",
        "scenes": {
            "school_start": {"title": "放学后的旧活动室", "text": "雨声敲在窗沿上。你推开旧活动室的门，看到她正把一摞社团申请表藏进抽屉。她抬头看你，语气很硬：‘你、你来得也太慢了吧。才不是在等你。’", "choices": [("问她是不是需要帮忙", "school_help", 2), ("假装没看见，坐到窗边", "school_window", 0), ("直接吐槽她明明在等人", "school_tease", 1)]},
            "school_help": {"title": "别扭的求助", "text": "她把申请表往你怀里一塞，又立刻别过脸：‘既然你这么闲，那就勉强让你帮一下。写错了我可不会原谅你。’纸角夹着一张写着你名字的便签。", "choices": [("认真帮她整理表格", "school_good", 3), ("问便签为什么写着你的名字", "school_note", 2)]},
            "school_window": {"title": "窗边的沉默", "text": "你坐到窗边。她沉默了一会儿，把一杯热茶推过来：‘冷死了还坐那里，真麻烦。喝不喝随你。’茶杯还冒着热气。", "choices": [("接过热茶道谢", "school_tea", 2), ("问她是不是早就准备好了", "school_tease", 1)]},
            "school_tease": {"title": "嘴硬回合", "text": "她的脸一下红了：‘谁等你了！只是刚好这里没人而已。你再乱说就把你赶出去。’但她并没有真的打开门。", "choices": [("收敛一点，问今天要做什么", "school_help", 2), ("继续逗她", "school_normal", -1)]},
            "school_note": {"title": "便签上的名字", "text": "她盯着便签，声音低了下去：‘因为社团名单里缺一个可靠的人。别误会，不是非你不可，只是你刚好还算能用。’", "choices": [("答应加入社团", "school_best", 4), ("说要考虑一下", "school_tea", 1)]},
            "school_tea": {"title": "热茶", "text": "你喝了一口茶。她偷偷看你的反应，又立刻移开视线：‘太烫了就慢点喝啊，笨。’雨声变小了。", "choices": [("说茶很好喝", "school_good", 2), ("问她明天还会在这里吗", "school_best", 3)]},
            "school_normal": {"title": "普通结局：被赶到门口", "text": "她终于把你推到门口，但最后还是塞给你一把伞：‘只是多出来的，别想太多。明天要是淋湿了，我可懒得管你。’", "choices": [], "ending": True},
            "school_good": {"title": "好结局：雨停之前", "text": "表格整理完时，雨刚好停了。她把书包递给你：‘走吧。只是顺路而已，才不是想和你一起回去。’", "choices": [], "ending": True},
            "school_best": {"title": "真结局：明天也来", "text": "她把社团钥匙放到你手心：‘明天也来。不是请求，是通知。你要是敢忘，我会很困扰的。’", "choices": [], "ending": True},
        },
    },
    "cafe": {
        "title": "雨幕下的临时咖啡店",
        "description": "打烊前的一小时，帮忙解决一场小小的店铺危机。",
        "start": "cafe_start",
        "scenes": {
            "cafe_start": {"title": "临时店员", "text": "你推门时，店里只剩一盏暖灯。她戴着围裙从柜台后探出头：‘正好缺人手。先说好，不是专门等你来帮忙。’", "choices": [("先问发生了什么", "cafe_problem", 2), ("直接拿起抹布开始收拾", "cafe_clean", 1), ("点一杯招牌饮品观察情况", "cafe_menu", 0)]},
            "cafe_problem": {"title": "最后一份订单", "text": "明早有一场小型展览，店里需要准备一批点心，可配方和清单对不上。她把两张纸递给你：‘别紧张，弄错了我会……我会重新教你的。’", "choices": [("核对清单和库存", "cafe_inventory", 3), ("先问她最擅长哪一项", "cafe_recipe", 2)]},
            "cafe_clean": {"title": "打烊前的默契", "text": "你们并肩收拾桌椅。她把最后一张椅子摆正：‘动作还算利落。要是每天都这样，倒也省事。’", "choices": [("提议一起检查库存", "cafe_inventory", 2), ("夸她管理得很好", "cafe_recipe", 2)]},
            "cafe_menu": {"title": "招牌饮品", "text": "她把饮品放到你面前，别开脸说：‘新品测试而已，不好喝也不许笑。’入口是清爽的柑橘味。", "choices": [("认真说出味道层次", "cafe_recipe", 3), ("故意说得很夸张", "cafe_clean", 0)]},
            "cafe_inventory": {"title": "库存清单", "text": "你们发现少的不是原料，而是标签贴错了。她松了口气，小声说：‘还好有你在……我是说，还好问题不难。’", "choices": [("重新整理标签", "cafe_good", 3), ("问她刚才是不是在夸你", "cafe_best", 2)]},
            "cafe_recipe": {"title": "试做时间", "text": "她站在你旁边指导比例，认真得不像平时那个嘴硬的人：‘看清楚了。你要是学会，明天就不用我一个人忙。’", "choices": [("认真记下步骤", "cafe_best", 4), ("说自己只负责品尝", "cafe_normal", -1)]},
            "cafe_normal": {"title": "普通结局：差点迟到", "text": "准备工作勉强完成。她把一杯饮品塞给你：‘辛苦费。别误会，是店里规定。’", "choices": [], "ending": True},
            "cafe_good": {"title": "好结局：第一批点心", "text": "第一批点心顺利出炉。她看着整齐的包装，终于笑了一下：‘明天也来吧，临时店员。’", "choices": [], "ending": True},
            "cafe_best": {"title": "真结局：固定席位", "text": "她在柜台边贴了一张小纸条：‘今日协助员，固定席位。’你问起时，她耳尖发红：‘只是方便排班，别想多了。’", "choices": [], "ending": True},
        },
    },
    "library": {
        "title": "图书馆的失物线索",
        "description": "安静的闭馆前，和冷静的管理员寻找一本消失的书。",
        "start": "library_start",
        "scenes": {
            "library_start": {"title": "闭馆前的书架", "text": "闭馆铃即将响起，你在书架间遇见她。她抱着登记册，眉头微皱：‘别挡路。虽然……如果你没急事，也可以帮我找一本书。’", "choices": [("问书的最后借阅记录", "library_record", 2), ("从书架编号开始排查", "library_shelf", 2), ("先去问前台", "library_front", 1)]},
            "library_record": {"title": "借阅记录", "text": "记录显示那本书最后被放在靠窗区域。她把登记册递给你：‘看仔细点。找到了的话，我请你喝热可可。只是谢礼。’", "choices": [("去靠窗区域找", "library_window", 3), ("检查归还车", "library_cart", 2)]},
            "library_shelf": {"title": "编号之间", "text": "你们沿着编号排查，发现有一本书被夹在相邻分类中。她轻轻敲了敲书脊：‘观察力不错。别得意，还有一本没找到。’", "choices": [("继续检查相邻分类", "library_cart", 3), ("请她描述另一本书", "library_record", 1)]},
            "library_front": {"title": "前台留言", "text": "前台留着一张便签：‘有人把书带到窗边座位。’她看完后叹气：‘线索倒是自己送上门了。’", "choices": [("去窗边座位", "library_window", 2), ("把便签归档", "library_shelf", 1)]},
            "library_window": {"title": "窗边的书页", "text": "窗边的书桌上放着一本打开的书，旁边还有一枚干枯的书签。她拿起书签：‘这个图案很眼熟。你觉得它属于哪本书？’", "choices": [("按主题寻找", "library_good", 3), ("按借阅时间寻找", "library_best", 3)]},
            "library_cart": {"title": "归还车里的秘密", "text": "最后一本书夹在归还车的底层。她松了口气：‘今天多亏你，不然我得加班。这个结果……还不错。’", "choices": [("帮她把书送回书架", "library_best", 4), ("提醒她该休息了", "library_good", 2)]},
            "library_good": {"title": "好结局：闭馆音乐", "text": "两本书都回到了正确的位置。闭馆音乐响起，她站在门口说：‘下次有空，继续来帮忙。图书馆会记得你的。’", "choices": [], "ending": True},
            "library_best": {"title": "真结局：借阅卡背面", "text": "她在你的借阅卡背面写下一个小小的书架编号：‘这是我推荐的书。看完之后，告诉我你觉得怎么样。’", "choices": [], "ending": True},
        },
    },
    "train": {
        "title": "末班车前的广播",
        "description": "夜晚车站、临时广播和一次互相帮忙的短途旅程。",
        "start": "train_start",
        "scenes": {
            "train_start": {"title": "末班车前", "text": "车站广播反复提醒末班车即将进站。她看着手里的纸袋，有些不自在地说：‘你也在等车？那就……暂时一起站着。’", "choices": [("问她是否需要看路线", "train_route", 2), ("提醒她检查车票", "train_ticket", 1), ("安静地站在一旁", "train_quiet", 1)]},
            "train_route": {"title": "临时改线", "text": "她的手机显示线路临时调整。她把屏幕转给你：‘别误会，我只是想确认一下，不是依赖你。’", "choices": [("一起核对替代路线", "train_map", 3), ("建议去服务台咨询", "train_service", 2)]},
            "train_ticket": {"title": "车票检查", "text": "她摸了摸口袋，表情一僵。车票夹在另一本书里。她接过车票，小声说：‘刚才只是没想起来。谢谢。’", "choices": [("提醒她收好", "train_quiet", 2), ("装作没听见感谢", "train_route", 1)]},
            "train_quiet": {"title": "站台的风", "text": "站台风有点大。她把纸袋往你这边挪了挪：‘这个位置挡风而已，你别误会。’", "choices": [("帮她看着纸袋", "train_service", 2), ("说其实你也觉得冷", "train_map", 2)]},
            "train_service": {"title": "服务台前", "text": "工作人员给出新的换乘方案。她认真记下时间：‘这样就不会错过了。你记性还行。’", "choices": [("确认最后一班车时间", "train_good", 3), ("让她把方案发给自己备份", "train_best", 3)]},
            "train_map": {"title": "路线图", "text": "你们发现最简单的路线只需要提前一站下车。她看着地图：‘明天我请你喝饮料。别拒绝，算是路线咨询费。’", "choices": [("答应下来", "train_best", 4), ("说不用客气", "train_good", 2)]},
            "train_good": {"title": "好结局：准时到站", "text": "列车准时进站。她在上车前回头：‘到家发个消息。只是确认行程，别想太多。’", "choices": [], "ending": True},
            "train_best": {"title": "真结局：下一站见", "text": "她把纸袋里的小点心分给你一半：‘下次别刚好错过末班车。下一站见。’", "choices": [], "ending": True},
        },
    },
}


def _load_state() -> dict[str, Any]:
    if not STATE_FILE.exists():
        return {}
    try:
        data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _save_state(data: dict[str, Any]) -> None:
    STATE_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def _stream_key(kwargs: dict[str, Any]) -> str:
    return str(kwargs.get("stream_id") or kwargs.get("session_id") or "default")


def _story_menu() -> str:
    lines = ["请选择一个故事："]
    for index, (story_id, story) in enumerate(STORIES.items(), 1):
        lines.append(f"{index}. {story_id}｜{story['title']}：{story['description']}")
    lines.append("发送 /gal start <编号或ID> 开始，例如 /gal start cafe")
    return "\n".join(lines)


def _resolve_story(arg: str) -> str | None:
    if arg.isdigit():
        index = int(arg) - 1
        ids = list(STORIES)
        return ids[index] if 0 <= index < len(ids) else None
    return arg if arg in STORIES else None


def _render(story_id: str, scene_id: str, record: dict[str, Any]) -> str:
    story = STORIES[story_id]
    scene = story["scenes"].get(scene_id) or story["scenes"][story["start"]]
    parts = [f"【{story['title']}】", f"【{scene['title']}】", scene["text"], f"好感度：{int(record.get('affection', 0))}"]
    choices = scene.get("choices") or []
    if choices:
        parts.append("选项：")
        parts.extend(f"{i}. {choice[0]}" for i, choice in enumerate(choices, 1))
        parts.append("发送 /gal choose <数字> 继续")
    else:
        parts.append("剧情结束。发送 /gal start 重新选择故事。")
    return "\n".join(parts)


class GalgamePlugin(MaiBotPlugin):
    def __init__(self) -> None:
        super().__init__()
        self._state = _load_state()
        self._lock = asyncio.Lock()

    async def on_load(self) -> None:
        self.ctx.logger.info("[galgame] loaded, stories=%d, sessions=%d", len(STORIES), len(self._state))

    async def on_unload(self) -> None:
        async with self._lock:
            await asyncio.to_thread(_save_state, self._state)

    async def on_config_update(self, scope: str, config_data: dict[str, object], version: str) -> None:
        del scope, config_data, version

    @Command("gal", description="文字 Galgame：stories / start / choose / status / end / help", pattern=r"^/gal(?:\s+(?P<action>stories|start|choose|status|end|help)(?:\s+(?P<arg>\S+))?)?\s*$")
    async def handle_gal(self, **kwargs: Any) -> tuple[bool, str, int]:
        stream_id = _stream_key(kwargs)
        groups = kwargs.get("matched_groups") or {}
        action = str(groups.get("action") or "stories").lower()
        arg = str(groups.get("arg") or "").strip()
        key = _stream_key(kwargs)
        if action in {"stories", "help"}:
            text = _story_menu() + "\n\n命令：/gal choose <数字> 选分支，/gal status 查看进度，/gal end 结束。"
        elif action == "start":
            text = await self._start(key, arg)
        elif action == "choose":
            text = await self._choose(key, arg)
        elif action == "status":
            text = await self._status(key)
        elif action == "end":
            text = await self._end(key)
        else:
            text = _story_menu()
        await self.ctx.send.text(text, stream_id)
        return True, text, 1

    async def _start(self, key: str, arg: str) -> str:
        story_id = _resolve_story(arg) if arg else None
        if not story_id:
            return _story_menu()
        async with self._lock:
            record = {"story": story_id, "scene": STORIES[story_id]["start"], "affection": 0, "history": []}
            self._state[key] = record
            await asyncio.to_thread(_save_state, self._state)
            return _render(story_id, record["scene"], record)

    async def _get_record(self, key: str) -> tuple[str, dict[str, Any]] | None:
        record = self._state.get(key)
        if not isinstance(record, dict):
            return None
        story_id = str(record.get("story") or "school")
        if story_id not in STORIES:
            story_id = "school"
        if "story" not in record:
            record["story"] = story_id
        return story_id, record

    async def _choose(self, key: str, arg: str) -> str:
        if not arg or not arg.isdigit():
            return "用法：/gal choose <数字>"
        async with self._lock:
            current = await self._get_record(key)
            if not current:
                return "还没有选择故事。发送 /gal 或 /gal start 查看故事目录。"
            story_id, record = current
            story = STORIES[story_id]
            scene_id = str(record.get("scene") or story["start"])
            scene = story["scenes"].get(scene_id, story["scenes"][story["start"]])
            choices = scene.get("choices") or []
            index = int(arg) - 1
            if not choices:
                return "当前剧情已经结束。发送 /gal start 重新选择故事。"
            if not 0 <= index < len(choices):
                return f"没有这个选项。请输入 1 到 {len(choices)}。"
            text, next_scene, score = choices[index]
            record.setdefault("history", []).append({"scene": scene_id, "choice": index + 1, "text": text})
            record["affection"] = int(record.get("affection", 0)) + int(score)
            record["scene"] = next_scene
            await asyncio.to_thread(_save_state, self._state)
            return _render(story_id, next_scene, record)

    async def _status(self, key: str) -> str:
        async with self._lock:
            current = await self._get_record(key)
            if not current:
                return _story_menu()
            story_id, record = current
            return _render(story_id, str(record.get("scene") or STORIES[story_id]["start"]), record)

    async def _end(self, key: str) -> str:
        async with self._lock:
            if key not in self._state:
                return "当前没有正在进行的剧情。"
            self._state.pop(key, None)
            await asyncio.to_thread(_save_state, self._state)
            return "已结束当前剧情。发送 /gal start 重新选择故事。"


def create_plugin() -> GalgamePlugin:
    return GalgamePlugin()
