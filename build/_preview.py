import re

p = "build/build.py"
s = open(p, encoding="utf-8").read()

# --- hero photo: the client's own fennel-in-a-bowl shot -----------------------
s = s.replace(
    '<div class="hero-visual hero-photo"><img src="%(pre)sassets/img/site/hero-hibiscus.jpg" alt="%(hero_alt)s" decoding="async"><div class="hero-tag">%(tag)s</div></div>',
    '<div class="hero-visual hero-photo"><img src="%(pre)sassets/img/site/hero-fennel.jpg" alt="%(hero_alt)s" decoding="async"><div class="hero-tag">%(tag)s</div></div>')

s = s.replace(
    'tag=("<b>كركديه سائب</b> مُفرز وجاهز للتعبئة" if lang == "ar" else "<b>Bulk hibiscus</b> graded and ready for packing")',
    'tag=("<b>شمر</b> من مزارع الفيوم" if lang == "ar" else "<b>Fennel</b> from our Fayoum farms")')

s = s.replace(
    'hero_alt=("كركديه مجفف سائب — دفعة جاهزة للفرز والتعبئة" if lang == "ar" else "Dried hibiscus in bulk, a graded lot ready for packing")',
    'hero_alt=("شمر مجفف في طبق فخاري، دفعة جاهزة للتصدير" if lang == "ar" else "Dried fennel in a terracotta bowl, a lot ready for export")')

# --- hero lead: two lines, product detail moves to the catalogue -------------
old_ar = '''        lead = ("ريحان، نعناع، بردقوش، بابونج وبقدونس من مزارعنا وشبكة مزارعي الفيوم؛ وكركديه من أسوان والسودان؛ "
                "وكمون وكزبرة وشمر وينسون؛ وصموغ وراتنجات وحنة. فرز وتجفيف وتعبئة، وشحن بالحاوية الكاملة من ثلاثة موانئ مصرية. "
                "أرسل المنتج والكمية وميناء الوصول، ونرسل لك عرض سعر مكتوب.")'''
new_ar = '''        lead = ("أعشاب وتوابل وصموغ من الفيوم، تُفرز وتُعبأ عندنا، وتُشحن بالحاوية الكاملة.")'''
assert old_ar in s
s = s.replace(old_ar, new_ar)

old_en = '''        lead = ("Basil, spearmint, marjoram, chamomile and parsley from our own farms and grower network in Fayoum; "
                "hibiscus from Aswan and Sudan; cumin, coriander, fennel and anise; gums, resins and henna. Dried, "
                "graded and packed, shipped by the full container from three Egyptian ports. Send the product, the "
                "quantity and your destination port, and we reply with a written quotation.")'''
new_en = '''        lead = ("Herbs, spices and gums from Fayoum, graded and packed here, shipped by the full container.")'''
assert old_en in s
s = s.replace(old_en, new_en)

# --- product detail lands in the catalogue section below ---------------------
s = s.replace(
    '        sec_lead = "تسعة وعشرون صنفاً في خمسة أقسام. كل صنف مكتوب عليه الجزء المتداول ومصدره، والمواصفات تُرسل مع عرض السعر."',
    '        sec_lead = ("ريحان ونعناع وبردقوش وبابونج وبقدونس وشمر من مزارعنا وشبكة مزارعي الفيوم، وكركديه من أسوان والسودان، "\n'
    '                    "وكمون وكزبرة وينسون، وصموغ وراتنجات وحنة. تسعة وعشرون صنفاً في خمسة أقسام، كل صنف مكتوب عليه الجزء "\n'
    '                    "المتداول ومصدره، والمواصفات تُرسل مع عرض السعر.")')

s = s.replace(
    '        sec_lead = "Twenty-nine products in five sections. Each one carries its part traded and where it comes from; the specification travels with the quotation."',
    '        sec_lead = ("Basil, spearmint, marjoram, chamomile, parsley and fennel from our own farms and grower network; hibiscus "\n'
    '                    "from Aswan and Sudan; cumin, coriander and anise; gums, resins and henna. Twenty-nine products in five "\n'
    '                    "sections, each one stating its part traded and its origin, the specification travelling with the quotation.")')

open(p, "w", encoding="utf-8").write(s)
print("build.py hero copy updated")
