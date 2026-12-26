# Arabic RTL Visual Acceptance Checklist

**Target:** Among Us Steam Build ID 26576233  
**Status:** Test plan only. No in-game RTL rendering is claimed.

Static JSON validation cannot prove that Arabic letters join correctly or that mixed Arabic/English text is ordered correctly. The following checks must be performed in a real target-build test environment before calling the translation usable.

## Test strings

Use these as temporary test labels, not as final game translations:

| Case | Test content | Expected result |
|---|---|---|
| Arabic joining | العربية جميلة | Letters connect in their contextual forms |
| Right-to-left sentence | الإعدادات ثم العودة | Reading order starts at the right |
| Mixed text | الرمز ABC-123 جاهز | Latin code remains readable and in correct order |
| Numbers | عدد اللاعبين 10 من 15 | Digits remain ordered and legible |
| Punctuation | هل أنت جاهز؟ نعم! | Punctuation appears at the intended visual edge |
| Brackets | الغرفة (A12) مفتوحة | Brackets and Latin token remain paired |
| Placeholder | مرحباً {playerName} | Placeholder is preserved and not reversed internally |
| Long label | إعدادات إمكانية الوصول والتحكم | Text fits or wraps without clipping |
| Small UI | حفظ / رجوع / إغلاق | Small buttons remain readable |
| Font fallback | عربي + English + 123 | Every glyph has a visible supported glyph |

The reusable test strings are stored in `Tests/rtl-visual-test-cases.json`. Run `python Tools/validate_rtl_fixtures.py` to confirm that the manual test set remains complete. This command validates fixture structure only; it does not inspect rendered pixels or prove RTL behavior.

## Required visual checks

- Arabic font asset contains the required Arabic glyph ranges and presentation forms.
- Contextual shaping joins letters correctly.
- Bidirectional algorithm handles Arabic, Latin, digits, punctuation, and placeholders.
- Text alignment is right-to-left where appropriate, without blindly mirroring every icon or layout.
- Buttons, menus, lobby panels, meeting UI, and results screens do not clip or overlap.
- Text remains legible at the game's supported UI scales and resolutions.
- Fallback language remains readable when an Arabic entry is missing.
- Reloading the custom language does not corrupt labels or duplicate menu entries.

## Runtime approach

See [RTL-RUNTIME-OPTIONS.md](RTL-RUNTIME-OPTIONS.md) for the current technical assessment. No RTL dependency has been selected because the target build's text component and version are not yet verified.

## Automated checks already available

Run:

~~~bash
python Tools/validate_translation_text.py
python Tools/validate_localization.py
~~~

The text validator checks key parity, placeholder parity, and unsafe Unicode control/surrogate characters. It intentionally does not pretend to validate shaping or visual RTL behavior.

## Release gate

Do not label Arabic localization complete until the complete visual checklist passes on the exact target build. Build ID 26576233 compatibility and LanguageAdder integration remain separate checks.
