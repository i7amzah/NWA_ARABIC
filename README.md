# NWA Arabic

مشروع NWA مستقل لإضافات Among Us على الكمبيوتر، بهوية NWA السوداء والرصاصية.

## اتجاه النسخة الحالية

**النسخة الحالية تبقى باللغة الإنجليزية.** لا يتم تفعيل التعريب العربي الآن؛ ملفات `Localization/ar/` وملفات RTL محفوظة كتحضير لمرحلة لاحقة فقط. بعد اكتمال الأساس التقني وتجهيز ملف LanguageAdder الإنجليزي الأصلي، يمكن مراجعة التعريب وإضافته كخيار لاحق دون تغيير لغة النسخة الحالية.

> هذه نسخة تأسيسية للمشروع وليست موداً جاهزاً للتثبيت. يلزم فحص ملفات نسخة لعبة مرخّصة ومتوافقة قبل ربط ملفات التعريب أو الأطقم داخل اللعبة.

## تنويه حقوقي مطلوب عند نشر المود

This mod is not affiliated with Among Us or Innersloth LLC, and the content contained therein is not endorsed or otherwise sponsored by Innersloth LLC. Portions of the materials contained herein are property of Innersloth LLC. © Innersloth LLC.

أي إصدار منشور يجب أن يعرض ختم المود المطلوب أثناء اللعب، وفق سياسة Innersloth. لا تضع ملفات اللعبة الأصلية ضمن الحزمة.

## مبادئ المشروع
- عدم تضمين ملفات اللعبة الأصلية أو إعادة توزيعها.
- إبقاء NWA Arabic مستقلاً عن NWA • IMPOSTOR.
- الحفاظ على آليات اللعبة الأصلية دون تغيير.
- إبقاء لغة النسخة الحالية الإنجليزية؛ التعريب العربي وRTL مؤجلان لمرحلة لاحقة.
- عدم إظهار هوية الإمبوستر من خلال الزي أو المؤثرات.
- استخدام أصول أصلية أو مرخّصة فقط.

## المجلدات
- `Localization/ar/`: نصوص التعريب العربية.
- `Localization/en/`: مفاتيح مرجعية إنجليزية للمقارنة.
- `Cosmetics/Outfits/`: تعريفات الأطقم وأصولها.
- `Cosmetics/Effects/`: تعريفات المؤثرات البصرية.
- `Artwork/Concepts/`: تسعة رسومات SVG أصلية للأطقم والمؤثرات.
- `Artwork/Masters/Outfits/`: نسخ بصرية نظيفة للأطقم الأربعة، مع الحفاظ على رسومات المفاهيم الأصلية.
- `Artwork/Masters/Effects/`: خمسة أصول SVG نظيفة وشفافة للمؤثرات، وليست ملفات تشغيل جاهزة.
- `Artwork/preview.html`: معرض HTML موحد لمعاينة الأطقم الأربعة والمؤثرات الخمسة.
- `Docs/OUTFIT-VISUAL-MASTERS.md`: يشرح ما أزيل من لوحات العرض وما يلزم قبل تصدير ملفات اللعبة.
- `Docs/OUTFIT-ARTWORK-PRODUCTION-CHECKLIST.md`: حالة إنتاج الرسومات وقائمة قبول كل طقم.
- `Docs/COSMETIC-IMAGE-DIMENSION-EVIDENCE.md`: يفرّق بين مواصفات Corsac ومواصفات FungleAPI ويمنع اعتماد أبعاد غير مثبتة.
- `Docs/FUNGLEAPI-CUSTOM-SKIN-IMPLEMENTATION-AUDIT.md`: تدقيق مصدر FungleAPI لمسار تسجيل الأطقم وتحميل الصور وحدود ما يمكن استنتاجه.\n- `Docs/FUNGLEAPI-CUSTOM-SKIN-CONTRACT.md`: عقد المصدر المؤكد لـCustomSkin وLateSprite وحقول SkinViewData، مع فصل ما ثبت عن متطلبات اختبار اللعبة.
- `Docs/SKINVIEWDATA-FIELD-REVIEW.md`: جرد حقول SkinViewData المرشحة من مصدر منفصل؛ لا توجد حقول معتمدة للتعيين قبل التحقق من نسخة اللعبة المستهدفة.
- `Docs/OUTFIT-EXPORT-MAPPING.md`: ربط كل طقم بملف SVG الأصلي ومسار PNG المخطط له، مع قائمة فحص مستقلة قبل اعتماده.
- `Docs/OUTFIT-VISUAL-REVIEW.md`: مراجعة الفروقات البصرية وإضافة شعار NWA واضح على صدر الأطقم الأربعة.
- `Docs/RELEASE-COMPLIANCE-CHECKLIST.md`: قائمة التزام سياسة Innersloth ومتطلبات ختم المود وإخلاء المسؤولية قبل أي إصدار.
- `Docs/FRAMEWORK-COMPATIBILITY-REVIEW.md`: مراجعة أدلة FungleAPI والبوابات المفتوحة قبل اعتماد التوافق مع Build ID المستهدف.
- `Docs/FUNGLEAPI-TARGET-BUILD-COMPATIBILITY-REVIEW.md`: مقارنة إصدار FungleAPI ومكتبات اللعبة مع Build ID المستهدف وتوثيق سبب إبقاء التوافق غير مؤكد.
- `Artwork/asset-manifest.json`: سجل الأصول ومعرّفاتها ومساراتها.
- `Artwork/Exports/export-manifest.json`: سجل منفصل لصادرات PNG؛ يترك الأبعاد وإعدادات Unity غير محددة حتى توثيقها من مسار FungleAPI المطابق.
- `Tools/validate_artwork.py`: فحص سلامة الرسومات وملف الأصول.
- `Tools/validate_cosmetic_exports.py`: فحص ترويسة PNG والشفافية والأبعاد والبصمة عند تسجيل أي تصدير.
- `Docs/COSMETIC-EXPORT-MANIFEST.md`: طريقة تسجيل وفحص صادرات الأطقم.
- `Tests/test_cosmetic_export_validation.py`: اختبارات آلية لفحص سجل التصدير وخصائص PNG.
- `Localization/mappings/`: ربط مفاتيح NWA بمعرّفات نصوص اللعبة بعد التحقق منها.
- `Tools/validate_string_mapping.py`: يمنع المعرّفات المخمّنة أو المكررة.
- `Tools/validate_translation_text.py`: يفحص تطابق المتغيرات النصية وسلامة Unicode.
- `Tests/`: اختبارات آلية لمطابقة المتغيرات، ورموز Unicode، وتحويل جرد أسماء النصوص، وحالات فحص RTL اليدوية.
- `Tests/rtl-visual-test-cases.json`: 12 حالة نصية لاختبار العربية والنص المختلط والرموز والحقول.
- `Tools/validate_rtl_fixtures.py`: يتحقق من اكتمال حالات الاختبار فقط، ولا يدّعي فحص شكل النص داخل اللعبة.
- `Docs/ARABIC-RTL-ACCEPTANCE-CHECKLIST.md`: قائمة اختبار التشكيل والاتجاه والخط والواجهات قبل اعتماد التعريب.
- `Docs/RTL-RUNTIME-OPTIONS.md`: تقييم تقني لمسار RTL وحدود النموذج التجريبي.
- `Docs/TMP-TEXT-EVIDENCE.md`: أدلة عامة على ظهور واجهات TMP في مشاريع Among Us وحدود ما تثبته بالنسبة إلى Build 26576233.
- `Docs/TARGET-UI-COMPONENT-MATRIX.md`: مصفوفة فحص شاشات اللعبة وأنواع مكوّنات النص المرشحة، مع تمييز ما لم يُتحقق منه على Build 26576233.
- `Examples/RTL/`: قالب طبقة عرض قابلة للتوصيل بمعالج RTL بعد التحقق؛ ليس ربطًا فعليًا باللعبة.
- `Examples/RTL/AdapterContract/`: مشروع .NET مستقل يترجم قالب طبقة RTL ويختبر عقده الأساسي دون اعتماد على ملفات اللعبة.
- `Tools/convert_stringnameutils_dump.py`: يحوّل جرد StringNames بصيغة JSON إلى صيغة الإدخال القياسية بعد توفيره من نسخة متوافقة.
- `Tools/build_languageadder_translation.py`: يولّد ملف ترجمة فقط من معرّفات مؤكدة وموجودة في جرد النسخة المستهدفة.
- `Docs/STRINGNAMEUTILS-INVENTORY-ASSESSMENT.md`: يشرح مسار استخراج المعرّفات وحدود توافق الأداة.
- `Docs/LANGUAGEADDER-ENGLISH-DUMP-HANDOFF.md`: خطوات تجهيز ملف English Dump المطلوب، وتسجيل مصدره، وفحصه دون ترقية المعرّفات تلقائياً.
- `Docs/STRINGNAMES-MAPPING-REVIEW-QUEUE.md`: قائمة مراجعة الـ86 مفتاحاً، مع توضيح أن حالة `verified` الحالية أولية وليست اعتماداً نهائياً داخل اللعبة.
- `Installer/`: تصميم حزمة التثبيت والإزالة بعد تحديد صيغة اللعبة.
- `Docs/`: التوافق والاختبارات وسجل التغييرات.
- `Docs/NWA-COSMETIC-EFFECTS-INTEGRATION-STATUS.md`: حالة ربط المؤثرات الخمسة وحدود ما يثبته تدقيق FungleAPI الحالي.
- `Docs/EFFECTS-PRODUCTION-CHECKLIST.md`: قائمة إنتاج وفحص المؤثرات الخمسة، مع شروط الحياد بين الأدوار والتنظيف الآمن واختبارات تعدد اللاعبين.
- `Docs/EFFECTS-VISUAL-MASTERS.md`: ربط رسومات المفاهيم بالأصول النظيفة وشروط التصدير اللاحقة.

## الحالة الحالية
- قرار النسخة الحالية: الإنجليزية هي اللغة المستخدمة الآن؛ لا يوجد تفعيل للتعريب العربي في هذه المرحلة. ملفات التعريب تبقى مرجعية للتحضير المستقبلي.
- تم إعداد أربعة تصاميم أطقم وخمسة تصاميم مؤثرات بصيغة SVG قابلة للتعديل.
- أضيفت نسخ Visual Masters نظيفة للأطقم الأربعة بعد إزالة عناصر العرض فقط، وحُوّل شعار NWA في النسخ الرئيسية إلى مسارات SVG لتجنب اختلاف الخطوط بين برامج التصدير؛ وهي ما تزال أصولاً بصرية وليست ملفات تركيب أو تثبيت للعبة.
- تمت إضافة سجل موحد للأصول وفحص تلقائي لها ضمن GitHub Actions.
- تمت إضافة سجل منفصل لصادرات الأطقم وأداة تحقق PNG؛ جميع الأطقم الأربعة ما تزال بحالة `not_exported` إلى أن تثبت مواصفات FungleAPI للنسخة المستهدفة.
- تمت إضافة أداة توليد معاينات PNG للعرض فقط؛ تُنشر كأثر CI مستقل ولا تُستخدم كصور تشغيل للعبة.
- تمت إضافة دليل تصدير وتسليم تقني في `Docs/ASSET-EXPORT-HANDOFF.md`.
- تمت كتابة خطة تنفيذ أصول الأطقم اعتماداً على مسار `CustomSkin` المثبت على مستوى المصدر، مع إبقاء حقول `SkinViewData` المرشحة غير معتمدة حتى التحقق من نسخة اللعبة المستهدفة.
- تمت مراجعة `CustomSkin` و`CosmeticManager` و`AssetLoader` مباشرة من مصدر FungleAPI؛ ثبت أن محمّل الصور ينشئ RGBA32 ويستخدم Pivot مركزيًا، بينما لا يفرض أبعادًا أو قيمة PPU موحدة. التفاصيل في وثيقة التدقيق.
- تمت إضافة قالب نقطة دخول للمود وقالب تسجيل الأطقم في `Examples/FungleAPI/`؛ كلاهما مسودة مصدرية غير مبنية.
- أضيفت ملاحظات تشغيل القوالب ومتطلبات الصور، ووثيقة `Docs/ARABIC-LOCALIZATION-INTEGRATION.md` التي توضح فجوة رمز اللغة `ar` واختلاف بنية JSON عن محمّل FungleAPI.
- فحص كود FungleAPI كشف عن مسار مبدئي للأطقم الكاملة عبر `CustomSkin`؛ التقييم موثق في `Docs/FUNGLEAPI-PIPELINE-ASSESSMENT.md`، ولم يُعتمد الإطار نهائياً بعد.
- الأصول الحالية رسومات مصدرية/مفاهيمية وليست ملفات تركيب جاهزة للعبة.
- أبعاد صور Corsac المنشورة لا تُستخدم كإعداد تصدير لأطقم FungleAPI؛ لم تُعتمد أبعاد أو PPU أو Pivot قبل وجود عينة مطابقة للنسخة المستهدفة.
- أضيف تقييم لمسار لغة مخصصة عبر LanguageAdder في `Docs/CUSTOM-ARABIC-LANGUAGE-BACKEND.md`؛ لم يثبت تشكيل العربية أو RTL بعد.
- أضيف قالب ربط لجميع مفاتيح المصدر الـ86، لكن أسماء `StringNames` بقيت فارغة عمداً حتى استخراج جرد مطابق للنسخة المستهدفة.
- توافق إطار المود مع Steam Build ID `26576233` لم يتم التحقق منه بعد؛ لذلك لا توجد حزمة تثبيت نهائية.
