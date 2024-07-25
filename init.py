import nuke, nukescripts
import os

nuke.pluginAddPath("./_Mods_KP")
nuke.pluginAddPath("./_Mods_Community")
nuke.pluginAddPath("./__icons")

root = nuke.root()
root['first_frame'].setValue(int(os.getenv("KP_FRAME_FIRST", 1001)))
root['last_frame'].setValue(int(os.getenv("KP_FRAME_LAST", 1101)))
root['fps'].setValue(int(os.getenv("KP_FPS", 24)))
root['format'].setValue(os.getenv("KP_FORMAT", "HD_1080"))
