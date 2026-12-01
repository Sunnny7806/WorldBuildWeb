import re
import random

ALLOWED_DICE_SIDES = (4,6,8,10,12,100,20)

def get_modifier(score: int) -> int:
    """D&D 5e stat puanından (örn: 14) bonus/ceza değerini (-5 ile +10 arası) hesaplar."""
    try:
        s = int(score)
        return (s - 10) // 2
    except (ValueError, TypeError):
        return 0

def format_modifier(score: int) -> str:
    """Puanın modifier'ını '+2' veya '-1' şeklinde string formatında döner."""
    mod = get_modifier(score)
    return f"+{mod}" if mod >= 0 else str(mod)

def roll_d20(bonus: int = 0) -> tuple[int, int]:
    """1d20 zarı atar. (doğal_zar, toplam) demetini döner."""
    natural = random.randint(1, 20)
    total = natural + bonus
    return natural, total

def roll_dice_values(count:int, sides: int, bonus:int = 0, mode:str="normal") ->  dict:
    valid = True
    if (not (1 <= count <= 10)) or sides not in ALLOWED_DICE_SIDES:
        valid = False
        return {"valid": False, "expr": "", "rolls": [], "chosen": None, "dropped": None, "bonus": bonus, "total": 0, "mode": "normal", "is_nat20": False, "is_nat1": False, "breakdown": "Geçersiz zar adedi veya zar tipi"}
    rolls = []
    if count == 1 and mode in ("adv","dis"):
        rolls.append(random.randint(1,sides))
        rolls.append(random.randint(1,sides))
        if mode == "adv":
            chosen = max(rolls)
            dropped = min(rolls)
        elif mode == "dis":
            chosen = min(rolls)
            dropped = max(rolls)
    else:
        for i in range(count):
            rolls.append(random.randint(1,sides))
        chosen = rolls[0] if count == 1 else None
        dropped = None
    if bonus == 0: 
        expr = f"{count}d{sides}"
        bonus_str = ""
    elif bonus > 0:
        expr = f"{count}d{sides}+{bonus}"
        bonus_str = f" + {bonus}"
    else:
        expr = f"{count}d{sides}{bonus}"
        bonus_str = f" - {abs(bonus)}"
    effective_mode = mode if (count==1 and mode in ("adv","dis"))else "normal"
    rolls_repr = ", ".join(map(str,rolls))
    if effective_mode != "normal":
        mode_tag = " [Avantaj] " if effective_mode == "adv" else " [Dezavantaj] "
    else: mode_tag = ""
    total = (chosen if effective_mode != "normal" else sum(rolls)) + bonus
    is_nat20 = bool(sides == 20 and chosen ==20) 
    is_nat1 = bool(sides == 20 and chosen == 1)
    breakdown = f"{count}d{sides}{mode_tag} [{rolls_repr}]{bonus_str} = {total}"
    zar = {"valid":valid,"expr":expr,"rolls":rolls,"chosen":chosen,"dropped":dropped,"bonus":bonus,"total":total,"mode":effective_mode,"is_nat20":is_nat20,"is_nat1":is_nat1,"breakdown":breakdown}
    return zar
    


def roll_detailed(expression:str, mode:str="normal") -> dict:
    clean_expr = str(expression).strip().replace(" ", "").lower()   
    # regex: (adet)d(zar_tipi)(opsiyonel +/- bonus)
    match = re.match(r'^(\d*)d(\d+)(?:([+-])(\d+))?$', clean_expr)
    if not match:
        # Eğer sadece düz bir sayıysa
        try:
            val = int(clean_expr)
            return {"valid": True, "expr": str(val), "rolls": [], "chosen": val, "dropped": None, "bonus": 0, "total": val, "mode": "normal", "is_nat20": False, "is_nat1": False, "breakdown": str(val)}
        except ValueError:
            return {"valid": False, "expr": "", "rolls": [], "chosen": None, "dropped": None, "bonus": 0, "total": 0, "mode": "normal", "is_nat20": False, "is_nat1": False, "breakdown": "Geçersiz zar adedi veya zar tipi"}
    count_str, sides_str, sign, bonus_str = match.groups()
    count = int(count_str) if count_str else 1
    sides = int(sides_str)
    bonus = int(bonus_str) if bonus_str else 0
    if sign == "-":
        bonus = -bonus
    return roll_dice_values(count,sides,bonus,mode=mode)
    

def roll_dice(expression: str) -> tuple[int, str]:
    res = roll_detailed(expression)
    return res["total"], res["breakdown"]
    
    

