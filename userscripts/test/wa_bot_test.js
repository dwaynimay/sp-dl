(function () {
    'use strict';

    // 🛠️ Fungsi Bantuan 1: Jeda (Sleep) berbasis Promise
    const sleep = (ms) => new Promise(resolve => setTimeout(resolve, ms));

    // 🛠️ Fungsi Bantuan 2: Generator Angka Acak untuk jeda yang tidak tertebak
    const randomInt = (min, max) => Math.floor(Math.random() * (max - min + 1)) + min;

    WPP.webpack.onReady(async function () {
        console.log("WAJS-WPP Ready - Mode Humanize Aktif 🧑‍💻");

        WPP.on('conn.authenticated', () => console.log('Authenticated!'));
        
        WPP.on('chat.new_message', async (msg) => {
            
            // Pastikan bukan pesan dari kita sendiri dan pesan memiliki teks
            if (!msg.fromMe && msg.body) {
                const pesan = msg.body.toLowerCase().trim();

                if (pesan === '!ping') {
                    console.log(`Menerima pesan '!ping' dari ${msg.from}. Memulai simulasi balasan...`);
                    
                    try {
                        // 🟢 LAKU 1: Jeda sebelum "membaca" pesan (simulasi orang lihat HP)
                        // Jeda acak antara 1,5 hingga 3 detik
                        await sleep(randomInt(1500, 3000)); 
                        
                        // Centang biru pesan (Read)
                        await WPP.chat.markIsRead(msg.from);

                        // 🟢 LAKU 2: Jeda berpikir/buka keyboard setelah membaca
                        // Jeda acak antara 1 hingga 2 detik
                        await sleep(randomInt(1000, 2000));

                        // 🟢 LAKU 3: Mengetik Pesan
                        // Hitung durasi seolah mengetik kata "pong" (misal 1 - 2,5 detik)
                        const durasiNgetik = randomInt(1000, 2500);
                        
                        // Munculkan status "sedang mengetik..." di HP pengirim
                        await WPP.chat.markIsComposing(msg.from, durasiNgetik);
                        
                        // Tunggu selama durasi mengetik tersebut sebelum pesannya benar-benar dikirim
                        await sleep(durasiNgetik);

                        // 🟢 LAKU 4: Kirim Balasan
                        await WPP.chat.sendTextMessage(msg.from, 'pong', {
                            quotedMsg: msg.id._serialized 
                        });
                        
                        console.log(`✅ Berhasil membalas 'pong' secara natural.`);
                    } catch (error) {
                        console.error("❌ Gagal mengirim pesan:", error);
                    }
                }
            }
        });
    });
})();