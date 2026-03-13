// ==UserScript==
// @name         WA-JS Spotify Downloader (Queue & VN Mode)
// @namespace    http://tampermonkey.net/
// @version      6.0
// @description  Bot WA Spotify Downloader (Antrean + Voice Note)
// @author       Dwaynimay
// @match        https://web.whatsapp.com/*
// @icon         https://www.google.com/s2/favicons?domain=whatsapp.com
// @grant        GM_xmlhttpRequest
// @connect      127.0.0.1
// @connect      localhost
// @connect      github.com
// @connect      githubusercontent.com
// ==/UserScript==

/* eslint-disable */

(function () {
    'use strict';

    console.log("🛠️ [TM] Memulai Jembatan Sandbox (Queue & VN Mode)...");

    // =====================================================================
    // BAGIAN 1: SISI TAMPERMONKEY (DI DALAM SANDBOX)
    // =====================================================================
    const PYTHON_API_URL = 'http://127.0.0.1:5000/download';

    window.addEventListener('message', function(event) {
        if (event.data && event.data.type === 'PANGGIL_DOWNLOADER') {
            const urlSpotify = event.data.url;
            const idChat = event.data.idChat;

            GM_xmlhttpRequest({
                method: "POST",
                url: PYTHON_API_URL,
                headers: { "Content-Type": "application/json" },
                data: JSON.stringify({ url: urlSpotify }),
                onload: function(response) {
                    try {
                        const data = JSON.parse(response.responseText);
                        window.postMessage({ type: 'JAWABAN_DOWNLOADER', hasil: data, idChat: idChat }, '*');
                    } catch (error) {
                        window.postMessage({ type: 'JAWABAN_DOWNLOADER', hasil: { success: false, error: "Gagal parse respon server." }, idChat: idChat }, '*');
                    }
                },
                onerror: function(error) {
                    window.postMessage({ type: 'JAWABAN_DOWNLOADER', hasil: { success: false, error: "Server Python mati / tidak merespon." }, idChat: idChat }, '*');
                }
            });
        }
    });

    // =====================================================================
    // BAGIAN 2: INJEKSI KE HALAMAN UTAMA WHATSAPP
    // =====================================================================

    GM_xmlhttpRequest({
        method: "GET",
        url: "https://github.com/wppconnect-team/wa-js/releases/download/nightly/wppconnect-wa.js",
        onload: function(response) {
            const waJsCode = response.responseText;

            const scriptBotHalaman = `
                // 🛡️ MEMORI INGATAN BOT
                const ingatanPesan = new Set();

                // 🚦 SISTEM ANTREAN (QUEUE)
                const antreanSpotify = [];
                let sedangMemprosesAntrean = false;

                // Regex Spotify
                const spotifyRegex = /(https?:\\/\\/(?:open|play)\\.spotify\\.com\\/(?:track|album|playlist)\\/[a-zA-Z0-9]+(?:[\\?&][a-zA-Z0-9_=&-]+)?)/i;

                function getChatId(msg) { return msg?.chat?.id?._serialized || msg?.from; }
                function getBody(msg) { return String(msg?.body || msg?.caption || msg?.content || '').trim(); }
                function isPesanSendiri(msg) { return msg?.id?.fromMe === true || msg?.fromMe === true; }

                const sleep = (ms) => new Promise(resolve => setTimeout(resolve, ms));
                const randomInt = (min, max) => Math.floor(Math.random() * (max - min + 1)) + min;

                function downloadViaBridge(urlSpotify, idChat) {
                    return new Promise((resolve) => {
                        const listener = (event) => {
                            if (event.data && event.data.type === 'JAWABAN_DOWNLOADER' && event.data.idChat === idChat) {
                                window.removeEventListener('message', listener);
                                resolve(event.data.hasil);
                            }
                        };
                        window.addEventListener('message', listener);
                        window.postMessage({ type: 'PANGGIL_DOWNLOADER', url: urlSpotify, idChat: idChat }, '*');
                    });
                }

                async function sendHumanizedMessage(to, text, quotedMsgId = null) {
                    try {
                        await sleep(randomInt(500, 1500));
                        await WPP.chat.markIsRead(to);
                        await sleep(randomInt(500, 1500));
                        const durasiNgetik = randomInt(500, 1500);
                        await WPP.chat.markIsComposing(to, durasiNgetik);
                        await sleep(durasiNgetik);

                        const options = quotedMsgId ? { quotedMsg: quotedMsgId } : {};
                        await WPP.chat.sendTextMessage(to, text, options);
                    } catch (error) {
                        console.error(\`❌ Gagal mengirim pesan:\`, error);
                    }
                }

                // 🚦 FUNGSI EKSEKUSI ANTREAN (WORKER)
                async function prosesAntrean() {
                    // Jika bot sedang sibuk memproses link lain, biarkan fungsi ini berhenti
                    // agar tidak terjadi eksekusi ganda (tumpang tindih)
                    if (sedangMemprosesAntrean) return;

                    sedangMemprosesAntrean = true;

                    // Selama masih ada link di dalam keranjang antrean, proses satu-satu
                    while (antreanSpotify.length > 0) {
                        // Ambil tugas paling depan (shift)
                        const tugas = antreanSpotify.shift();

                        console.log(\`🤖 [Queue] Memproses antrean untuk: \${tugas.url}\`);
                        await sendHumanizedMessage(tugas.chatId, '🎧 Audio sedang disiapkan...', tugas.idPesanUnik);

                        // Tembak ke Python via Bridge
                        const data = await downloadViaBridge(tugas.url, tugas.chatId);

                        if (data && data.success) {
                            const base64Audio = \`data:\${data.mimetype};base64,\${data.base64}\`;

                            // 🎙️ KIRIM SEBAGAI VOICE NOTE (PTT)
                            await WPP.chat.sendFileMessage(
                                tugas.chatId,
                                base64Audio,
                                {
                                    type: 'audio',
                                    isPtt: true, // <--- INI KUNCI UTAMA AGAR JADI VOICE NOTE
                                    filename: data.filename,
                                }
                            );

                            await sendHumanizedMessage(tugas.chatId, \`✅ Selesai:\\n🎵 *\${data.title}*\\n🎤 \${data.artist}\`);
                            console.log(\`✅ Berhasil mengirim VN lagu: \${data.title}\`);
                        } else {
                            await sendHumanizedMessage(tugas.chatId, \`❌ Gagal memproses: \${data ? data.error : 'Unknown Error'}\`, tugas.idPesanUnik);
                        }
                    }

                    // Jika array sudah kosong, tandai bot sedang menganggur
                    sedangMemprosesAntrean = false;
                }

                async function prosesPesan(msg) {
                    const idPesanUnik = msg?.id?._serialized;

                    if (!idPesanUnik || ingatanPesan.has(idPesanUnik)) return;

                    const body = getBody(msg);
                    if (!body || isPesanSendiri(msg)) {
                        ingatanPesan.add(idPesanUnik);
                        return;
                    }

                    const chatId = getChatId(msg);
                    if (!chatId) return;

                    ingatanPesan.add(idPesanUnik);

                    // 1. Cek Link Spotify
                    const match = body.match(spotifyRegex);

                    if (match) {
                        const urlSpotify = match[0];

                        // Hitung posisi antrean (jika bot lagi sibuk, berarti dia antre)
                        const posisiAntrean = antreanSpotify.length + (sedangMemprosesAntrean ? 1 : 0);
                        if (posisiAntrean > 0) {
                             await sendHumanizedMessage(chatId, \`📝 Link diterima. Kamu ada di antrean ke-\${posisiAntrean}. Sabar ya...\`, idPesanUnik);
                        }

                        // Masukkan link ke dalam keranjang antrean
                        antreanSpotify.push({
                            url: urlSpotify,
                            chatId: chatId,
                            idPesanUnik: idPesanUnik
                        });

                        // Panggil mesin pekerja antrean (worker)
                        prosesAntrean();
                    }

                    // 2. Command Lain
                    const pesanLower = body.toLowerCase();
                    if (pesanLower === '!ping') {
                        await sendHumanizedMessage(chatId, 'Pong! Bot Spotify Aktif 🎵', idPesanUnik);
                    }
                    if (pesanLower === '!halo') {
                        await sendHumanizedMessage(chatId, 'Halo! Kirim link Spotify aja kesini, nanti aku download-in jadi Voice Note.');
                    }
                }

                const startBot = () => {
                    if (typeof WPP === 'undefined' || typeof WPP.webpack === 'undefined') {
                        setTimeout(startBot, 1000);
                        return;
                    }

                    WPP.webpack.onReady(() => {
                        console.log('✅ [Spotify-Bot] WPPConnect Ready di Halaman Utama!');

                        WPP.removeAllListeners('chat.new_message');
                        WPP.on('chat.new_message', async (msg) => {
                            await prosesPesan(msg);
                        });
                        console.log('🚀 [Spotify-Bot] Sistem Antrean & VN siap digunakan!');
                    });
                };

                startBot();
            `;

            const finalCode = waJsCode + "\n\n" + scriptBotHalaman;
            const blob = new Blob([finalCode], { type: 'application/javascript' });
            const scriptEl = document.createElement('script');
            scriptEl.src = URL.createObjectURL(blob);
            document.head.appendChild(scriptEl);

            console.log("💉 [TM] Injeksi berhasil! Menunggu inisialisasi WPP...");
        }
    });

})();