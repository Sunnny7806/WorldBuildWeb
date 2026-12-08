"""D&D 5e Büyü Materyalleri, Altın (gp) Değerleri ve Büyü Odakları Kataloğu."""

_TR_ORDER = "0123456789abcçdefgğhıijklmnoöpqrsştuüvwxyz"
_TR_RANK = {ch: idx for idx, ch in enumerate(_TR_ORDER)}


def tr_lower(text: str) -> str:
    """Türkçe büyük/küçük harf dönüşümünü İ/I farkını koruyarak yapar."""
    return (text or "").replace("İ", "i").replace("I", "ı").lower()


def tr_sort_key(text: str) -> tuple:
    """Türkçe alfabeye (A–Z, Ç/Ğ/I/İ/Ö/Ş/Ü doğru sırada) uygun sıralama anahtarı döner."""
    return tuple(_TR_RANK.get(ch, 1000 + ord(ch)) for ch in tr_lower(text))


def filter_materials(materials: list, query: str = "", category: str = "Tümü") -> list:
    """Materyal listesini kategori ve arama terimine göre A–Z sıralı süzer."""
    q = tr_lower((query or "").strip())
    filtered = [
        m for m in materials
        if (category == "Tümü" or m.category == category)
        and (
            not q
            or q in tr_lower(m.name)
            or q in tr_lower(getattr(m, "description", ""))
            or q in tr_lower(getattr(m, "category", ""))
        )
    ]
    return sorted(filtered, key=lambda m: tr_sort_key(m.name))


DND5E_SPELL_MATERIALS: list[tuple[str, str, str, str]] = [
    # ==========================================================
    # 1. DEĞERLİ VE TÜKETİLEN BÜYÜ MATERYALLERİ (CONSUMED)
    # ==========================================================
    ("Elmas Tozu (Diamond Dust) — 25 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "tutam", "Büyü: Nondetection (PHB) · Focus ikame edilemez"),
    ("Elmas Tozu (Diamond Dust) — 100 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "adet", "Büyüler: Greater Restoration, Stoneskin (PHB) · Focus ikame edilemez"),
    ("Elmas Tozu & Tütsü — 200 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "set", "Büyü: Glyph of Warding (PHB) · Focus ikame edilemez"),
    ("Elmaslar (Diamonds) — 300 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "adet", "Büyü: Revivify (PHB) · Focus ikame edilemez"),
    ("Elmas (Diamond) — 500 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "adet", "Büyüler: Raise Dead (PHB), Mighty Fortress (XGE) · Focus ikame edilemez"),
    ("Elmas (Diamond) — 1.000 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "adet", "Büyüler: Resurrection, Clone (PHB) · Focus ikame edilemez"),
    ("Elmas & Opal Tozu + Cıva/Fosfor — 1.000 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "set", "Büyü: Symbol (PHB) · Focus ikame edilemez"),
    ("Elmas, Zümrüt, Yakut & Safir Tozu — 5.000 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "kutu", "Büyü: Sequester (PHB) · Focus ikame edilemez"),
    ("Elmas Tozlu Kum Saati — 5.000 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "adet", "Büyü: Time Ravage (EGtW) · Focus ikame edilemez"),
    ("Elmaslar & Kutsal Su — 25.000 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "set", "Büyü: True Resurrection (PHB) · Focus ikame edilemez"),

    ("Altın Sikke (2 gp Vergi) — 2 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "set (2 gp)", "Büyüler: Jim's Glowing Coin, Gift of Gab (AI) · Focus ikame edilemez"),
    ("Royalty Harcı (Altın Sikke) — 1 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "adet", "Büyü: Jim's Magic Missile (AI) · Büyü seviyesi +1 gp artar"),
    ("Kurşun Bazlı Mürekkep (Lead Ink) — 10 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "şişe", "Büyü: Illusory Script (PHB) · Focus ikame edilemez"),
    ("Odun Kömürü, Tütsü & Otlar — 10 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "set", "Büyü: Find Familiar (PHB) · Pirinç mangalda yakılır"),
    ("Bal & Yeşim Tozu (Jade Dust) — 10 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "porsiyon", "Büyü: Magic Mouth (PHB) · Focus ikame edilemez"),
    ("Altın Tozu (Gold Dust) — 25 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "kesecik", "Büyüler: Arcane Lock (PHB), Immovable Object (EGtW) · Focus ikame edilemez"),
    ("Toz Gümüş (Powdered Silver) — 25 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "kesecik", "Büyü: Ceremony (XGE) · Focus ikame edilemez"),
    ("Tütsü & Dini Adak (Incense & Offering) — 25 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "set", "Büyüler: Divination, Commune with Nature (PHB) · Focus ikame edilemez"),
    ("Mantar, Safran & Yağ Göz Merhemi — 25 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "kavanoz", "Büyü: True Seeing (PHB) · Focus ikame edilemez"),
    ("Yakut Tozu (Ruby Dust) — 50 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "kesecik", "Büyü: Continual Flame (PHB) · Focus ikame edilemez"),
    ("Değerli Taşlı Nadir Tebeşir & Mürekkep — 50 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "set", "Büyü: Teleportation Circle (PHB) · Focus ikame edilemez"),
    ("Beyaz İnci (White Pearl) — 100 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "adet", "Büyü: Fortune's Favor (EGtW) · Focus ikame edilemez"),
    ("Kutsal Su veya Toz Gümüş/Demir — 100 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "set", "Büyü: Magic Circle (PHB) · Focus ikame edilemez"),
    ("Oymalı Gümüş Çubuk — 100 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "adet", "Büyü: Astral Projection (PHB, kişi başı) · Jacinth ile birlikte"),
    ("Nadir Tütsü (Incense) — 250 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "paket", "Büyü: Legend Lore (PHB) · 4 adet 50 gp fildişi şerit de gerekir"),
    ("Cıva Şişesi & Bez Bebek (Quicksilver & Doll) — 500 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "set", "Büyü: Create Magen (IDRotF) · + 1.500 gp kristal çubuk gerekir"),
    ("Akik Taşı (Agate) — 1.000 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "adet", "Büyü: Awaken (PHB) · Focus ikame edilemez"),
    ("Kutsal Otlar, Yağlar & Tütsü — 1.000 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "sandık", "Büyü: Hallow (PHB) · Focus ikame edilemez"),
    ("Kıymetli Mücevher (Planar Jewel) — 1.000 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "adet", "Büyü: Planar Binding (PHB) · Focus ikame edilemez"),
    ("Nadir Yağlar & Merhemler — 1.000 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "set", "Büyü: Reincarnate (PHB) · Focus ikame edilemez"),
    ("Mücevher Kakmalı Kâse (Gem Bowl) — 1.000 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "adet", "Büyü: Heroes' Feast (PHB) · Focus ikame edilemez"),
    ("Sümbül Taşı (Jacinth) — 1.000 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "adet", "Büyü: Astral Projection (PHB, kişi başı) · + 100 gp gümüş çubuk"),
    ("Yakut Tozu (Ruby Dust) — 1.500 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "kesecik", "Büyü: Simulacrum (PHB) · Kar/buz ve hedef parçasıyla"),
    ("Mühürlü Klon Kabı / Sarkofag — 2.000 gp [Tüketilir]", "Büyü Materyali (Değerli / Tüketilen)", "adet", "Büyü: Clone (PHB) · + 1.000 gp elmas ve doku parçası gerekir"),

    # ==========================================================
    # 2. DEĞERLİ VE KALICI BÜYÜ MATERYALLERİ (REUSABLE / ODAK)
    # ==========================================================
    ("Bakır Sikke Çifti (2 cp) — 0,02 gp", "Büyü Materyali (Değerli / Kalıcı)", "çift", "Büyü: Gentle Repose (PHB) · Süre boyunca cesedin gözlerinde durur"),
    ("Yakın Dövüş Silahı (Melee Weapon) — 0,1 gp (1 sp)+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyüler: Booming Blade, Green-Flame Blade (TCE), Steel Wind Strike (XGE)"),
    ("Küçük Temsili Maket (Replica) — 5 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Project Image (PHB) · Tüketilmez"),
    ("Kutsal Sembol (Tapınak Odağı) — 5 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Temple of the Gods (XGE) · + Kutsal su, tüketilmez"),
    ("Minyatür Fildişi Kapı, Mermer & Gümüş Kaşık Seti — 15 gp (3×5 gp)", "Büyü Materyali (Değerli / Kalıcı)", "set", "Büyü: Mordenkainen's Magnificent Mansion (PHB) · Her parça min 5 gp"),
    ("Küçük Gümüş Çubuk (Silver Rod) — 10 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Guards and Wards (PHB) · Diğer basit bileşenlerle"),
    ("İşaretli Fal Çubukları / Kemikleri — 25 gp+", "Büyü Materyali (Değerli / Kalıcı)", "set", "Büyü: Augury (PHB) · Tüketilmez"),
    ("Bilgi Kitabı (Tome) — 25 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Borrowed Knowledge (SCC) · Tüketilmez"),
    ("Yün & Yeşim Tozu (Jade Dust) — 25 gp+", "Büyü Materyali (Değerli / Kalıcı)", "set", "Büyü: Programmed Illusion (PHB) · PHB'de tüketilmez"),
    ("Elmas (Chromatic Diamond) — 50 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Chromatic Orb (PHB) · Tüketilmez"),
    ("Cazip Mücevher (Gem) — 50 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Incite Greed (AI) · Tüketilmez"),
    ("Minyatür Sandık Kopyası — 50 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Leomund's Secret Chest (PHB) · 5.000 gp büyük sandıkla birlikte"),
    ("İnci (Pearl) — 100 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Identify (PHB) · + Baykuş tüyü, tüketilmez"),
    ("Cam Göz veya Mücevherli Boynuz — 100 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Clairvoyance (PHB) · Tüketilmez"),
    ("Platin Yüzük Çifti (2×50 gp) — 100 gp+", "Büyü Materyali (Değerli / Kalıcı)", "çift", "Büyü: Warding Bond (PHB) · İki kişi de takar, tüketilmez"),
    ("Küçük Gümüş Kafes — 100 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Soul Cage (XGE) · Tüketilmez"),
    ("Siyah Oniks Taşı (Black Onyx) — 150 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Create Undead (PHB, ceset başı) · Toprak ve acı su çömlekleriyle"),
    ("Mücevher İçi Hortlak Gözü — 150 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Shadow of Moil (XGE) · Tüketilmez"),
    ("4 Fildişi Şerit Seti (4×50 gp) — 200 gp+", "Büyü Materyali (Değerli / Kalıcı)", "set", "Büyü: Legend Lore (PHB) · + 250 gp tütsü gerekir"),
    ("Yaldızlı Meşe Palamudu (Gilded Acorn) — 200 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Summon Beast (TCE) · Tüketilmez"),
    ("Çatallı Metal Düzlem Çubuğu (Tuning Fork) — 250 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Plane Shift (PHB) · Hedef düzleme akortlu, tüketilmez"),
    ("Minyatür Platin Kılıç — 250 gp", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Mordenkainen's Sword (PHB) · Tüketilmez"),
    ("Yaldızlı Çiçek (Gilded Flower) — 300 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Summon Fey (TCE) · Tüketilmez"),
    ("Gözyaşı İçeren Mücevher — 300 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Summon Shadowspawn (TCE) · Tüketilmez"),
    ("Yaldızlı Kafatası (Gilded Skull) — 300 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Summon Undead (TCE) · Tüketilmez"),
    ("Platin Kakmalı Şişe (Dokunaç & Göz) — 400 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Summon Aberration (TCE) · Tüketilmez"),
    ("Süslü Taş & Metal Kilitli Kutu — 400 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Summon Construct (TCE) · Tüketilmez"),
    ("Altın Telkari Şişe (4 Element) — 400 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Summon Elemental (TCE) · Tüketilmez"),
    ("Yaldızlı Ölüm Kartı — 400 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Spirit of Death (BMT) · Tüketilmez"),
    ("Altın Emanet Kutusu (Golden Reliquary) — 500 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Summon Celestial (TCE) · Tüketilmez"),
    ("Ejderha İşlemeli Nesne / Heykelcik — 500 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyüler: Summon Draconic Spirit, Draconic Transformation (FTD) · Tüketilmez"),
    ("Dış Düzlem Sembollü Nesne — 500 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Tasha's Otherworldly Guise (TCE) · Tüketilmez"),
    ("Ruh Kabı (Mücevher / Kristal / Kap) — 500 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Magic Jar (PHB) · Tüketilmez"),
    ("Hapishane Odağı (HD Başına) — 500 gp / Hit Die", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Imprisonment (PHB) · Seçilen hapishane türüne göre özel bileşen"),
    ("Yakut Kakmalı Şişe (Ruby-Inlaid Vial) — 600 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Summon Fiend (TCE) · Tüketilmez"),
    ("Yakut (Ruby) — 999 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Infernal Calling (XGE) · Tüketilmez"),
    ("Kehanet Odağı (Kristal Küre / Gümüş Ayna) — 1.000 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Scrying (PHB) · Tüketilmez"),
    ("Safir (Sapphire) — 1.000 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Drawmij's Instant Summons (PHB) · Her eşya için ayrı safir, kırılana dek kalıcı"),
    ("Mücevherli Hançer (Jeweled Dagger) — 1.000 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Create Homunculus (XGE) · Hançer kalıcı (kil/kül/adamotu tüketilir)"),
    ("Kutsal Su, Nadir Tütsü & Yakut Tozu — 1.000 gp+", "Büyü Materyali (Değerli / Kalıcı)", "set", "Büyü: Forbiddance (PHB) · Normalde kalıcı (30 gün üst üste atılırsa tüketilir)"),
    ("Kutsal Kalıntılı Minik Reliquary — 1.000 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Holy Aura (PHB) · Tüketilmez"),
    ("Yakut Tozu (Ruby Dust) — 1.500 gp", "Büyü Materyali (Değerli / Kalıcı)", "kesecik", "Büyü: Forcecage (PHB) · RAW kuralına göre tüketilmez"),
    ("Mücevherli Fildişi Heykelcik — 1.500 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Contingency (PHB) · Tüketilmez"),
    ("İşlemeli Kristal Çubuk (Crystal Rod) — 1.500 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Create Magen (IDRotF) · + 500 gp cıva ve bez bebek gerekir"),
    ("Yeşim Tacı (Jade Circlet) — 1.500 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Shapechange (PHB) · Başa takılır, tüketilmez"),
    ("Nadir Sandık (3×2×2 ft Secret Chest) — 5.000 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Leomund's Secret Chest (PHB) · + 50 gp minyatür kopya ile"),
    ("Elmas (Gate Diamond) — 5.000 gp+", "Büyü Materyali (Değerli / Kalıcı)", "adet", "Büyü: Gate (PHB) · RAW kuralına göre tüketilmez"),

    # ==========================================================
    # 3. BÜYÜ ODAKLARI VE EKİPMAN (PHB STANDART FİYATLAR)
    # ==========================================================
    ("Bileşen Kesesi (Component Pouch) — 25 gp", "Büyü Odağı (Focus & Kese)", "adet", "PHB · Altın bedeli olmayan tüm standart büyü materyallerini karşılar"),
    ("Arcane Focus: Kristal — 10 gp", "Büyü Odağı (Focus & Kese)", "adet", "PHB · Bard/Sorcerer/Warlock/Wizard için bedelsiz materyal yerine geçer"),
    ("Arcane Focus: Küre (Orb) — 20 gp", "Büyü Odağı (Focus & Kese)", "adet", "PHB · Bedelsiz materyal bileşenleri yerine kullanılır"),
    ("Arcane Focus: Çubuk (Rod) — 10 gp", "Büyü Odağı (Focus & Kese)", "adet", "PHB · Bedelsiz materyal bileşenleri yerine kullanılır"),
    ("Arcane Focus: Asa (Staff) — 5 gp", "Büyü Odağı (Focus & Kese)", "adet", "PHB · Quarterstaff olarak da kullanılabilir"),
    ("Arcane Focus: Değnek (Wand) — 10 gp", "Büyü Odağı (Focus & Kese)", "adet", "PHB · Bedelsiz materyal bileşenleri yerine kullanılır"),
    ("Druidic Focus: Ökse Otu Dalı (Sprig of Mistletoe) — 1 gp", "Büyü Odağı (Focus & Kese)", "adet", "PHB · Druid büyüleri için odak"),
    ("Druidic Focus: Totem — 1 gp", "Büyü Odağı (Focus & Kese)", "adet", "PHB · Druid büyüleri için odak"),
    ("Druidic Focus: Ahşap Asa (Wooden Staff) — 5 gp", "Büyü Odağı (Focus & Kese)", "adet", "PHB · Druid büyüleri için odak"),
    ("Druidic Focus: Porsukağacı Değnek (Yew Wand) — 10 gp", "Büyü Odağı (Focus & Kese)", "adet", "PHB · Druid büyüleri için odak"),
    ("Holy Symbol: Muska / Kolye (Amulet) — 5 gp", "Büyü Odağı (Focus & Kese)", "adet", "PHB · Cleric/Paladin için kutsal odak"),
    ("Holy Symbol: Kalkan Arması (Emblem) — 5 gp", "Büyü Odağı (Focus & Kese)", "adet", "PHB · Kalkan veya cübbeye işlenen kutsal odak"),
    ("Holy Symbol: Emanet Kutusu (Reliquary) — 5 gp", "Büyü Odağı (Focus & Kese)", "adet", "PHB · Cleric/Paladin için kutsal odak"),
    ("Büyü Kitabı (Spellbook) — 50 gp", "Büyü Odağı (Focus & Kese)", "adet", "PHB · Wizard büyüleri (ek büyü kopyalama: seviye başına 50 gp ince mürekkep)"),
    ("Kutsal Su Şişesi (Holy Water) — 25 gp", "Büyü Odağı (Focus & Kese)", "şişe", "PHB · Bless, Protection from Evil and Good, Commune vb."),

    # ==========================================================
    # 4. BEDELSİZ KLASİK MATERYALLER (0 gp — FOCUS İKAMESİ)
    # ==========================================================
    ("Yarasa Gübresi & Kükürt (Bat Guano & Sulfur) — 0 gp", "Büyü Materyali (Bedelsiz / Klasik)", "porsiyon", "Büyüler: Fireball, Delayed Blast Fireball · Focus ile ikame edilir"),
    ("Bakır Tel Parçası (Copper Wire) — 0 gp", "Büyü Materyali (Bedelsiz / Klasik)", "adet", "Büyü: Message · Focus ile ikame edilir"),
    ("Örümcek Ağı (Spiderweb) — 0 gp", "Büyü Materyali (Bedelsiz / Klasik)", "tutam", "Büyü: Web · Focus ile ikame edilir"),
    ("Yün Parçası (Bit of Fleece) — 0 gp", "Büyü Materyali (Bedelsiz / Klasik)", "adet", "Büyüler: Minor Illusion, Silent Image, Major Image · Focus ile ikame edilir"),
    ("Küçük Tüy (Feather) — 0 gp", "Büyü Materyali (Bedelsiz / Klasik)", "adet", "Büyüler: Feather Fall, Fly · Focus ile ikame edilir"),
    ("Cam Çubuk & Kürk (Glass Rod & Fur) — 0 gp", "Büyü Materyali (Bedelsiz / Klasik)", "set", "Büyü: Lightning Bolt · Focus ile ikame edilir"),
    ("Yarasa Kürkü & Kehribar/Balmumu — 0 gp", "Büyü Materyali (Bedelsiz / Klasik)", "set", "Büyü: Darkness · Focus ile ikame edilir"),
    ("Tereyağı veya Domuz Yağı (Butter / Pork Rind) — 0 gp", "Büyü Materyali (Bedelsiz / Klasik)", "porsiyon", "Büyü: Grease · Focus ile ikame edilir"),
    ("Demir Talaşı / Tozu (Powdered Iron) — 0 gp", "Büyü Materyali (Bedelsiz / Klasik)", "kesecik", "Büyüler: Antimagic Field, Hold Person (küçük düz demir çubuk) · Focus ile ikame edilir"),
    ("Gümüş Çan & İnce Gümüş Tel — 0 gp", "Büyü Materyali (Bedelsiz / Klasik)", "set", "Büyü: Alarm · Focus ile ikame edilir"),
    ("Ateşböceği veya Fosforlu Yosun — 0 gp", "Büyü Materyali (Bedelsiz / Klasik)", "adet", "Büyü: Light · Focus ile ikame edilir"),
    ("Bir Tutam Tuz (Pinch of Salt) — 0 gp", "Büyü Materyali (Bedelsiz / Klasik)", "tutam", "Büyüler: Comprehend Languages (kurum & tuz), Gentle Repose · Focus ile ikame edilir"),
    ("Kirpik & Arap Zamkı (Eyelash in Gum Arabic) — 0 gp", "Büyü Materyali (Bedelsiz / Klasik)", "adet", "Büyü: Invisibility · Focus ile ikame edilir"),
    ("Canlı Örümcek & Az Yağ (Live Spider & Oil) — 0 gp", "Büyü Materyali (Bedelsiz / Klasik)", "adet", "Büyü: Spider Climb · Focus ile ikame edilir"),
    ("Akrep İğnesi / Yılan Dili & Bal Peteği — 0 gp", "Büyü Materyali (Bedelsiz / Klasik)", "set", "Büyüler: Suggestion, Ray of Sickness · Focus ile ikame edilir"),
    ("Kil, Kül & Adamotu Kökü — 0 gp [Tüketilir]", "Büyü Materyali (Bedelsiz / Klasik)", "porsiyon", "Büyü: Create Homunculus (XGE) · 1.000 gp mücevherli hançerle birlikte"),
    ("24 Saatlik İnsansı Kanı Şişesi — 0 gp (Nadir)", "Büyü Materyali (Bedelsiz / Klasik)", "şişe", "Büyüler: Summon Lesser Demons, Summon Greater Demon (XGE) · Çember için tüketilebilir"),
]
