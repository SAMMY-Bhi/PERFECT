from engine.script_tools import split_into_scenes, make_visual_prompts

def test_split_into_scenes_keeps_text():
    source = "First scene. Second scene."
    scenes = split_into_scenes(source, max_chars=15)
    assert len(scenes) == 2
    assert "First scene." in scenes[0]

def test_visual_prompts_are_generated():
    prompts = make_visual_prompts("A bright sunrise.", "cinematic")
    assert len(prompts) == 1
    assert prompts[0].startswith("cinematic")
