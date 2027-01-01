from players.base import Player
import memory.main
from memory.main import battle_cursor_3
import time
import xbox
FFXC = xbox.controller_handle()
from memory.unlocks import get_unlocked_abilities_by_type
import logging
logger = logging.getLogger(__name__)


class LuluImpl(Player):
    def __init__(self):
        super().__init__("Lulu", 5, [0, 20, 21, 1])
        
    def overdrive(self, spell_pos:int=0, spell_name:str=None):
        while not memory.main.other_battle_menu():
            xbox.tap_left()
        while not memory.main.interior_battle_menu():
            xbox.menu_b()
        
        locked_pos = 99
        if spell_name:
            unlocked_spells = get_unlocked_abilities_by_type(self.raw_id())["Black Magic"]
            
            for key in unlocked_spells:
                # logger.manip(key)
                if key['name'] == spell_name:
                    locked_pos = key['position']
            if locked_pos == 99:
                locked_pos = 0
        else:
            locked_pos = spell_pos
    
        while battle_cursor_3() != locked_pos:
            while battle_cursor_3() != locked_pos:
                if battle_cursor_3() % 2 != locked_pos % 2:
                    xbox.tap_right()
                elif battle_cursor_3() < locked_pos:
                    xbox.tap_down()
                else:
                    xbox.tap_up()
            memory.main.wait_frames(1)
        xbox.tap_confirm()
        xbox.tap_confirm()
        xbox.tap_confirm()
        xbox.tap_confirm()
        xbox.tap_confirm()

        logger.warning("Lulu overdrive start")
        start_time = time.time()
        duration = 10  # Number of seconds to perform the overdrive.
        while time.time() < start_time + duration:


            FFXC.right_stick(-1,-1)
            memory.main.wait_frames(1)
            FFXC.right_stick(-1,1)
            memory.main.wait_frames(1)
            FFXC.right_stick(1,1)
            memory.main.wait_frames(1)
            FFXC.right_stick(1,-1)
            memory.main.wait_frames(1)
        FFXC.right_stick(0,0)
        FFXC.set_value('d_pad', 0)
        logger.warning("Lulu overdrive end")
        


Lulu = LuluImpl()
