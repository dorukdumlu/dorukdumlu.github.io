---
title: Türkçe STT karşılaştırması: telefonda numarayı hangi model doğru yazıyor?
date: 2026-12-31
slug: turkce-stt-karsilastirma
lang: tr
translation: turkish-speech-to-text-comparison
status: published
part: Sesten yazıya
went_in: [person] altı bir iki sekiz… | arayanın söylediği numara
came_out: [wrong] 6 1 2 3 4 5 6 7 8… | Whisper'ın yazdığı
summary: Sekiz modeli gerçek telefon hattından geçmiş 1.759 Türkçe kayıtta karşılaştırdım. Soniox, Deepgram ve Google 167 uzun numaranın 147 ya da 148'ini doğru yazdı. Zor aramalarda fark açılıyor, canlı görüşmede ise Deepgram'ın hangi modelini seçtiğiniz her şeyi değiştiriyor.
description: Soniox, Deepgram, Google, ElevenLabs, OpenAI, AssemblyAI, Speechmatics ve Whisper aynı 1.759 Türkçe telefon kaydında. Hata oranı, numaralar, canlı fiyat.
notes:
  - WER and long numbers from santral-numbers out/tables_corrected.txt (681 numbers, 167 long, 104 calls). Model outputs are the ones published with ThinkVoice-Santral, run 16 and 17 December 2026.
  - Split by line, long numbers of 124 standard and 43 challenging, counted on 2026-12-31 from santral-numbers out/numbers.jsonl. Not in an English post. WER by line from the dataset's results/tables/wer_condition.csv.
  - Live Deepgram from santral-numbers streaming branch, streaming/PROTOCOL.md results and results.txt, 27 December 2026. Flux is flux-general-multi-v1.5 with language_hint tr, 8 kHz.
  - Opening clip AJ_JxcWwgtGhynE_U006. Whisper also counts up in AJ_a6AXugecLiLt_U006 and AJ_BvHVvkpnKMJd_U008.
  - 126 of 128 from posts/long-numbers-agreement.md. Short answers from posts/short-answers-stt.md.
  - Prices read on 2026-12-31 on soniox.com, elevenlabs.io, deepgram.com, ai.google.dev, assemblyai.com, speechmatics.com and developers.openai.com. Deepgram's is a promotion, 0.0048 a minute, was 0.0077. OpenAI is gpt-live-transcribe at 0.017 a minute.
related:
  - turkce-tts-karsilastirma
  - long-numbers-agreement
  - short-answers-stt
---
Arayan, numarasını tek tek söylüyor: altı, bir, iki, sekiz, beş, dokuz, üç, sıfır. Beş model doğru yazdı. OpenAI son
sıfırı atladı. Speechmatics de atladı, üstelik bir haneyi yanlış yazdı. Whisper ise "6, 1, 2" dedikten sonra 3, 4, 5
diye 30'a kadar saydı.

Asistan bu numarayla müşterinin kaydını bulamaz. Bu yüzden modelleri telefon kayıtlarında karşılaştırdım ve kelimelerin
yanında numaralara ayrıca baktım.

## Sekiz model, aynı 1.759 kayıt

Kayıtlar [ThinkVoice-Santral](https://huggingface.co/datasets/ThinkVoiceAI/ThinkVoice-Santral) setinden. İnsanlar 104
kez bir yapay zeka asistanını aramış, ellerindeki rol kartına göre konuşmuş. Ses 8 kHz telefon hattından geçmiş. Seti
hazırlayanlar sekiz modelin yazdıklarını da yayınlamış. Kelime hatası onların ölçümü, numaraları ben puanladım.

Uzun numara, beş ya da daha çok haneli numara demek: müşteri, sipariş ya da telefon numarası gibi. Tek hanesi bile
yanlışsa yanlış saydım.

| Model | Kelime hatası | Doğru uzun numara, 167'de |
|---|---|---|
| Soniox stt-async-v6 | %9,4 | 148 |
| Deepgram nova-3 | %10,8 | 148 |
| Google gemini-transcribe-1 | %11,9 | 147 |
| ElevenLabs scribe_v3 | %12,4 | 136 |
| OpenAI gpt-transcribe | %13,7 | 127 |
| AssemblyAI stt-3-7 | %14,4 | 136 |
| Speechmatics enhanced | %15,4 | 109 |
| Whisper large-v3 | %18,9 | 124 |

Numarada ilk üç arasında bir birinci yok. 148 ile 147'nin farkı bir numara, güven aralıkları da neredeyse aynı: Soniox
için %83–94, Google için %82–93.

En iyi model bile sekiz dokuz numaradan birini yanlış yazıyor. Numarayı müşteriye geri okumadan işlem yapmayın.

## Zor aramada fark açılıyor

Setteki 104 aramanın 25'i bilerek zorlaştırılmış. Arayan gürültülü bir yerden, günlük dille konuşuyor. Asistan da adını
harf harf söyletmek gibi zor şeyler istiyor. Aynı numaraları buna göre ayırınca tablo değişiyor.

| Model | Normal arama, 124'te | Zor arama, 43'te |
|---|---|---|
| Soniox | 117 | 31 |
| Deepgram nova-3 | 118 | 30 |
| Google | 117 | 30 |
| ElevenLabs | 113 | 23 |
| AssemblyAI | 115 | 21 |
| OpenAI | 111 | 16 |
| Whisper large-v3 | 108 | 16 |
| Speechmatics | 95 | 14 |

Normal aramada Speechmatics dışındaki yedi model birbirine yakın. Zor aramada OpenAI ve Whisper 43 numaranın 16'sını
yazabildi, ilk üç model 30 ya da 31'ini.

Modeli ofiste, kulaklıkla denerseniz bu farkı görmezsiniz. Denemeyi sokaktan, hoparlörü açık bir telefonla yapın.

## Canlı görüşmede Deepgram: nova-3 iyi, Flux değil

Yukarıdaki sonuçlar bitmiş ses dosyalarından. Asistan ise sesi konuşma sürerken alır. Aynı 1.759 kaydı Deepgram'a canlı
görüşme hızında gönderdim.

| Deepgram | Kelime hatası | Uzun numarası doğru cevap, 162'de |
|---|---|---|
| nova-3, dosyadan | %10,8 | 142 |
| nova-3, canlı | %11,8 | 137 |
| Flux, canlı | %44,1 | 61 |

nova-3 canlıda az kaybediyor. Flux, Deepgram'ın sesli asistanlar için önerdiği yeni model ve Türkçeyi destekliyor. Dili
Türkçe diye belirttim, yine de 1.759 kaydın 596'sında başka dillerden kelimeler yazdı.

Pipecat ya da LiveKit ile Deepgram kullanıyorsanız model adına bakın. Türkçe için `nova-3` ve `language="tr"` seçin.

Öbür yedi modelin canlı sürümünü denemedim.

## Kısa cevaplar: "on iki" deyince

Asistan "Kaç bardak içersiniz?" diye sorunca müşteri tek kelimeyle cevap verir. Bunun için 120 kısa ve zor cevabı
dizüstü bilgisayarın mikrofonuna okudum: "on iki", "hayır", "on puan" gibi. Tabloda, yazılan metinden doğru cevabın
çıkarılabildiği kayıtlar var.

| Model | Doğru cevap, 120'de |
|---|---|
| Google Chirp 3, kelime listesiyle | 97 |
| Google Chirp 3 | 92 |
| ElevenLabs Scribe v2 | 78 |
| Whisper large-v3-turbo | 69 |

Kelime listesi, modele beklediğiniz cevapları önceden vermek demek. Sayıları, "evet" ve "hayır"ı ekleyin.

Whisper kısa cevaplarda video altyazısı uyduruyor. "On puan" dedim, "İzlediğiniz için teşekkür ederim." yazdı.

## Canlı kullanımın fiyatı

| Şirket | Canlı ses, saat başı |
|---|---|
| Soniox | 0,12 $ |
| ElevenLabs | 0,22 $ |
| Deepgram nova-3 | 0,29 $ |
| Google | 0,38 $ |
| AssemblyAI, asistanlar için | 0,45 $ |
| Speechmatics | 0,54 $ |
| OpenAI | 1,02 $ |

Fiyatları 31 Aralık 2026'da şirketlerin kendi sayfalarından aldım. Deepgram'ınki kampanya fiyatı, normali 0,46 $.
Whisper large-v3 açık kaynak, kendi sunucunuzda çalışır. Şirketlerin çoğunda canlı model, yukarıda dosyayla denenen
modelden ayrı.

## Hangisini seçmeli

- **Canlı telefon asistanı:** Deepgram nova-3. Canlıda ölçtüğüm ve sonucu iyi çıkan model bu. Soniox'un canlı modelini de
  deneyin; dosyada en az hatayı o yaptı, fiyatı da en düşük.
- **Arama kayıtlarını yazıya dökmek:** Soniox. Zor aramada kelime hatası %17,8, Deepgram'ınki %25,4.
- **Evet, hayır ve kısa sayılar:** Google Chirp 3, kelime listesiyle.
- **Hesap ya da sipariş numarası:** İki model birden. Soniox ile Deepgram 128 cevapta aynı numarayı yazdı, 126'sı doğruydu.
  Aynı yazmadılarsa asistan numarayı yeniden sorsun.
- **Kendi sunucunuzda çalışacaksa:** Whisper. Sessiz ve gürültülü yerleri ona hiç göndermeyin, yoksa uyduruyor.

İki modeli karşılaştırırken Soniox'un rakam, Deepgram'ın Türkçede kelime yazdığını unutmayın. "215 836" ile "iki yüz on
beş sekiz yüz otuz altı" aynı numara.

## Sınırlar

- Arayanlar on kişi ve rol yapıyorlar. Numaralar da rol kartlarından, bazıları birkaç aramada geçiyor.
- Zor aramalarda yalnızca 43 numara var. İlk üç modeli orada da birbirinden ayıramam.
- Sekiz model 16 ve 17 Aralık 2026'da, dosyayla ve varsayılana yakın ayarlarla çalıştırılmış. Kelime listesi verilmemiş.
- Flux'ın neden başka dillere kaydığını araştırmadım. Sesi 16 kHz'e çevirip yeniden denedim, 162 cevabın 59'u doğru çıktı.
- Kısa cevapların hepsi benim sesim ve telefondan geçmedi. O testteki modeller büyük tablodakilerle aynı sürüm değil.

## Kendiniz deneyin

Puanlama kodu ve bütün tablolar [santral-numbers](https://github.com/dorukdumlu/santral-numbers) deposunda. Yeniden
puanlamak için API anahtarı gerekmez, kurulum README'de:

```bash
python -X utf8 scripts/score.py
```

İki modelin aynı numarayı yazması ne kadar güvenilir, onu [ayrı bir yazıda](../long-numbers-agreement/index.html)
anlattım. Kısa cevapların ayrıntıları da [burada](../short-answers-stt/index.html). İkisi de İngilizce.
