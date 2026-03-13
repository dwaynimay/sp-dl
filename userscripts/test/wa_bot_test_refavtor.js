(function () {
    'use strict';

    const sleep = (ms) => new Promise(resolve => setTimeout(resolve, ms));
    const randomInt = (min, max) => Math.floor(Math.random() * (max - min + 1)) + min;

    /**
     * Fungsi reusable untuk membalas pesan dengan simulasi gaya manusia.
     * * @param {string} to - Nomor tujuan (msg.from)
     * @param {string} text - Teks balasan yang akan dikirim
     * @param {string} [quotedMsgId=null] - ID pesan yang ingin di-reply/quote (opsional)
     */
    async function sendHumanizedMessage(to, text, quotedMsgId = null) {
        try {
            // 1. Jeda sebelum membaca pesan (Read)
            await sleep(randomInt(500, 1500));
            await WPP.chat.markIsRead(to);
            
            // 2. Jeda setelah membaca, sebelum mulai mengetik
            await sleep(randomInt(500, 1500));

            // 3. Kalkulasi durasi ngetik. 
            // Opsional: Kamu bisa ubah ini menjadi dinamis berdasarkan panjang teks.
            // Contoh: const durasiNgetik = Math.max(500, text.length * 50);
            const durasiNgetik = randomInt(500, 1500); 
            
            await WPP.chat.markIsComposing(to, durasiNgetik);
            
            // 4. Tunggu selama "proses mengetik"
            await sleep(durasiNgetik);

            // 5. Kirim pesan
            const options = quotedMsgId ? { quotedMsg: quotedMsgId } : {};
            await WPP.chat.sendTextMessage(to, text, options);

        } catch (error) {
            console.error(`❌ Gagal mengirim pesan humanized ke ${to}:`, error);
        }
    }

    // Eksekusi WPP
    WPP.webpack.onReady(async function () {
        console.log("WAJS-WPP Ready - Mode Humanize Aktif 🧑‍💻");

        WPP.on('conn.authenticated', () => console.log('Authenticated!'));
        WPP.on('chat.new_message', async (msg) => {
            if (!msg.fromMe && msg.body) {
                const pesan = msg.body.toLowerCase().trim();

                // --- PENGGUNAAN FUNGSI ---
                
                if (pesan === '!ping') {
                    console.log(`Menerima '!ping' dari ${msg.from}.`);
                    // Tinggal panggil 1 baris ini, lengkap dengan quote:
                    await sendHumanizedMessage(msg.from, 'Memproses lagu...', msg.id._serialized);
                }

                if (pesan === '!halo') {
                    console.log(`Menerima '!halo' dari ${msg.from}.`);
                    // Contoh penggunaan tanpa quote:
                    await sendHumanizedMessage(msg.from, 'Halo juga! Ada yang bisa dibantu hari ini?');
                }
            }
        });
    });
})();