---
title: Türkçe TTS karşılaştırması: sayıları hangisi doğru okuyor?
date: 2026-12-31
slug: turkce-tts-karsilastirma
lang: tr
translation: turkish-text-to-speech-comparison
status: published
part: Metinden sese
went_in: 0718 | doğrulama kodu
came_out: [wrong] sinks | ses tanımanın duyduğu
summary: Bir bankanın sesli asistanının kuracağı 67 cümleyi ElevenLabs, Google, Cartesia ve Piper'a okuttum. ElevenLabs Flash ilk hâliyle sonuncu oldu, tek ayarla birinciliğe çıktı. Google'ın takıldığı yer nokta, Cartesia'nınki kuruş, Piper'ınki tarih.
description: ElevenLabs, Google, Cartesia ve Piper aynı 67 Türkçe cümleyi okudu. Hangisi tarihi, tutarı, telefon numarasını yanlış okuyor ve nasıl düzelir?
notes:
  - All numbers come from posts/tts-numbers.md and posts/cartesia-turkish-prices.md; no new synthesis. Scorer re-run on the saved results on 2026-12-31, same totals.
  - Table by kind: tr-tts-norm-bench results/tts_input/per_line.json (strict column), grouped by the id prefix, with the same three hand-accepted readings (id-02 and id-03 on Google, id-02 on ElevenLabs "on"). "Diğer" is sym (6) and ctrl (8). Column sums 23, 64, 60, 53, 47, 42.
  - Quoted readings are what balbal-v2 wrote, in results/tts_input/asr/raw.*. "Yedi ses" on the spelled-out lines is ElevenLabs Flash Daniel, four Google voices, Cartesia Kerem, Piper dfki-medium.
  - ElevenLabs models page and convert page re-read 2026-12-31; both still say what the post says.
  - Not measured and said so in the limits: Eleven v4, naturalness.
related:
  - tts-numbers
  - cartesia-turkish-prices
  - one-dot-three-bugs
---
ElevenLabs Flash v2.5'e "Doğrulama kodunuz 0718." cümlesini verin, dili de Türkçe seçin. Sayı duymazsınız. Bu sesi
yazıya döken iki modelden biri "sinks" yazdı, öbürü "SYNX".

Kodu "sıfır yedi bir sekiz" diye yazınca aynı ses tertemiz okuyor. Yani sesin Türkçesi iyi, takıldığı yer rakamı
kelimeye çevirmek.

Sesli asistan bütün gün tarih, tutar, telefon numarası ve kod okur. Ben de Türkçe sesleri kulağa ne kadar hoş
geldiklerine göre değil, sayıları doğru okuyup okumadıklarına göre karşılaştırdım.

## 67 cümlenin kaçı doğru okundu

Cümleleri bir bankanın ya da sigortanın asistanı kuracakmış gibi yazdım: tarih, doğrulama kodu, telefon, IBAN, saat,
faiz oranı, tutar, taksit sırası. Rakamları da bir dil modelinin yazacağı gibi bıraktım. Sesleri telefon kalitesine
indirdim ve iki ses tanıma modeline yazdırdım. İkisinden biri sayıları doğru duyduysa cümleyi doğru saydım.

| Ses | Doğru okunan, 67 cümlede |
|---|---|
| ElevenLabs Flash v2.5, normalizasyon açık | 64 |
| Google WaveNet E | 60 |
| Google Standard A | 60 |
| Google Chirp 3 HD, Charon | 54 (59) |
| Google Chirp 3 HD, Kore | 53 (58) |
| Cartesia Sonic 3, Kerem | 47 (49) |
| Piper, dfki-medium | 42 |
| ElevenLabs v3 | 33 (34) |
| ElevenLabs Multilingual v2 | 24 (27) |
| ElevenLabs Flash v2.5, ilk hâli | 23 (25) |

Parantezdeki sayı, "virgül" demeden okunan ondalıkları da doğru sayınca çıkan sonuç. `34,75` için "otuz dört yetmiş beş"
gibi. Fiyatı böyle söyleyen çok, ama kabul ettiğim okunuşlar arasında yoktu.

Aynı cümleleri rakamsız, okunuşuyla yazıp verdiğimde denediğim yedi sesin yedisi de 67'de 67 yaptı. Farkı yaratan,
rakamı kelimeye çeviren adım.

## Hangisi neyi yanlış okuyor

| Doğru okunan | Flash, ilk hâli | Flash, ayar açık | Google WaveNet E | Google Chirp 3 HD Kore | Cartesia | Piper |
|---|---|---|---|---|---|---|
| Tarih (8) | 0 | 8 | 8 | 8 | 6 | 0 |
| Sıfırla başlayan kod (6) | 3 | 6 | 6 | 6 | 5 | 6 |
| Telefon numarası (6) | 0 | 6 | 5 | 4 | 3 | 6 |
| IBAN, poliçe, takip numarası (5) | 0 | 5 | 4 | 4 | 5 | 1 |
| Saat (8) | 4 | 5 | 7 | 7 | 5 | 4 |
| Yüzde ve ondalık (7) | 2 | 7 | 7 | 4 | 4 | 6 |
| Tutar (8) | 1 | 8 | 7 | 4 | 1 | 6 |
| Sıra sayısı, "3. taksit" (5) | 5 | 5 | 5 | 5 | 5 | 1 |
| Diğer (14) | 8 | 14 | 11 | 11 | 13 | 12 |

Toplam puana bakıp seçmeyin. Asistanınız randevu veriyorsa tarih ve saat satırına, tahsilat yapıyorsa tutar satırına
bakın.

## ElevenLabs: tek ayar, 23'ten 64'e

Flash v2.5'in ilk hâlinde kaçan cümlelerin çoğunda sayı ya hiç yok ya da başka bir sese dönmüş. Kaçan 44 cümleden
rastgele 15'ini kendim dinledim, hiçbirinde doğru sayıyı duymadım. Üçünde yanlış bir sayı vardı: "1.250 kişi", "bir
birki yüz elli kişi" olmuştu. Kalan 12'sinde sayı hiç seçilmiyordu.

Ayarın adı `apply_text_normalization`. Varsayılanı `auto`, ve ElevenLabs'in [model
sayfası](https://elevenlabs.io/docs/overview/models) Flash v2.5'te normalizasyonun gecikmeyi düşük tutmak için kapalı
geldiğini yazıyor. `"on"` yapınca aynı ses 67'de 64'e çıktı. Kaçan üçü, sıfırları da söylediği saatler: 09:00 için
"sıfır dokuz sıfır sıfır" gibi.

Bedeli küçük. Sayı geçen cümlelerde ilk ses HTTP'de 59 ms, WebSocket'te 42 ms geç geldi.

Pipecat bu ayarı siz yazmadıkça göndermiyor, LiveKit eklentisi `auto` gönderiyor. İkisinde de açmak bir satır:

```python
# Pipecat
tts = ElevenLabsTTSService(
    api_key=key,
    settings=ElevenLabsTTSService.Settings(
        model="eleven_flash_v2_5",
        voice=voice_id,
        language=Language.TR,
        apply_text_normalization="on",
    ),
)

# LiveKit Agents
tts = elevenlabs.TTS(
    model="eleven_flash_v2_5",
    voice_id=voice_id,
    language="tr",
    apply_text_normalization="on",
)
```

ElevenLabs sayılar için Multilingual v2'yi öneriyor. Türkçede o da 67'de 24'te kaldı.

## Google: cümle sayıyla bitince sıra sayısı oluyor

"3. taksit" yazınca "üçüncü taksit" okunur. Google aynı kuralı cümlenin sonundaki noktaya da uyguluyor.

<!-- figure: turkce-tts-nokta -->

"Kalan borcunuz 1250." cümlesi "bin iki yüz ellinci" diye bitiyor. Sayıyla biten 20 cümleyi dört Google sesine noktalı
ve noktasız okuttum. Noktalı 80 okumanın hepsinde iki modelden en az biri sıra sayısı duydu, noktasızlarda hiçbiri
duymadı.

Dil modeli cümlesini noktayla bitirir, tutar da çoğu zaman en sona gelir. Cümleyi sayıyla değil kelimeyle bitirin:
"Kalan borcunuz 1250 lira." Saati `14.45` değil `14:45` yazın, yoksa "on dördüncü kırk beşte" diyor. `₺` yerine de
"lira" yazın, çünkü Google "₺250"yi yalnızca "iki yüz elli" diye okuyor.

## Cartesia: kuruşlar ve uzun numaralar

Cartesia Sonic 3, sekiz tutarın birini doğru okudu. "349,90 TL" için "üç yüz kırk dokuz virgül dokuz", "1250TL" için
"bir iki beş sıfır" dedi. `0850 222 23 35` numarasının son hanesini de yuttu.

<!-- figure: turkce-tts-kurus -->

Bu üç kayıt Cartesia'nın başka bir sesiyle yaptığım ayrı bir denemeden. Orada da çözüm aynı çıktı: "249 lira 90 kuruş"
diye yazınca iki denemenin ikisinde de doğru okudu.

## Piper: tarihler ve sıra sayıları

Piper kendi bilgisayarınızda çalışır ve ücretsizdir, ama sayıları espeak-ng'ye bırakır. Sekiz tarihin sekizini de yanlış
okudu: "on dört nokta sıfır üç nokta bin dokuz yüz seksen sekiz". "3. taksiti" de "üç taksiti" oldu. Müşteri bunu üç
taksiti gecikmiş diye anlar.

## Araya normalizer koyunca Google, Cartesia ve Piper en az 65

Normalizer, metin sese gitmeden önce rakamları kelimeye çeviren küçük bir programdır. Türkçe için üç açık kaynak
normalizer denedim: turkce-normalize, normalizer-tr ve trnorm-js. Dört Google sesinin ve Piper'ın önüne üçünü de koydum,
hepsi 67'de 65 ile 67 arasında kaldı. Cartesia'yı yalnızca turkce-normalize ile denedim, 47'den 67'ye çıktı.

turkce-normalize'a benim de katkım var; bu cümlelerde çıkan bazı hataları orada ben düzelttim.

## Sesinizi yayına almadan önce

- **ElevenLabs Flash v2.5 kullanıyorsanız:** `apply_text_normalization` ayarını `"on"` yapın, saatleri ayrıca dinleyin.
- **Google kullanıyorsanız:** Hiçbir cümle sayıyla bitmesin. Saatte iki nokta, parada "lira" kullanın.
- **Cartesia ya da Piper kullanıyorsanız:** Araya bir normalizer koyun.
- **Hangisini kullanırsanız kullanın:** Asistanınıza bir tarih, bir telefon numarası, kuruşlu bir tutar ve sıfırla
  başlayan bir kod okutun. Dört cümle, bir dakika sürer.

## Sınırlar

- 67 cümlenin hepsini ben yazdım, hepsi banka ve sigorta cümlesi. Adres, plaka, ölçü birimi ve isim yok.
- Her cümle her sese bir kez okutuldu. Türlere ayrılmış tabloda satırlar 5 ile 14 cümle arasında; bir iki cümlelik farka
  anlam yüklemeyin.
- Neyin doğru okunduğuna iki ses tanıma modeli karar verdi. Ben ElevenLabs'in kaçırdığı 15 cümleyi dinledim.
- Seslerin ne kadar doğal olduğunu ölçmedim.
- Ölçümler Aralık 2026'dan. ElevenLabs'in v4 modeli bu testte yok.

## Kendiniz deneyin

Cümleler, kayıtlı sonuçlar ve puanlama kodu [tr-tts-norm-bench](https://github.com/dorukdumlu/tr-tts-norm-bench)
deposunda. Kayıtlı sonuçları yeniden puanlamak için anahtar gerekmez:

```bash
python asr/score_tts.py results/tts_input/asr
```

Komut Google seslerinde iki, normalizasyonu açık Flash'ta bir cümle az sayar. O IBAN ve poliçe numaraları doğru okundu,
ama kodun tanımadığı bir gruplamayla. Rakam rakam kontrol edip elle ekledim.

Ölçümün bütün ayrıntıları, güven aralıkları ve öbür komutlar [İngilizce yazıda](../tts-numbers/index.html).
