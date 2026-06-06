use ignore::{WalkBuilder, WalkState};
use memchr::memmem;
use memmap2::MmapOptions;
use std::env;
use std::fs::File;
use std::io::{self, Read, Write};
use std::process;
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::Arc;
use std::thread;
use std::time::Instant; // YENİ: Zaman ölçüm kütüphanesi

fn main() {
    // MOTOR ÇALIŞTIĞI AN KRONOMETREYİ BAŞLAT
    let baslangic_zamani = Instant::now();

    let args: Vec<String> = env::args().collect();
    if args.len() < 3 {
        eprintln!("Hata: Eksik argüman girdiniz!");
        process::exit(1);
    }

    let aranacak_kelime_str = args[1].clone();
    let byte_kelime = aranacak_kelime_str.as_bytes().to_vec(); 
    let klasor_yolu = &args[2];

    let dur_sinyali = Arc::new(AtomicBool::new(false));
    let dur_sinyali_clone = Arc::clone(&dur_sinyali);

    let cekirdek_sayisi = thread::available_parallelism().map(|n| n.get()).unwrap_or(4);

    WalkBuilder::new(klasor_yolu)
        .threads(cekirdek_sayisi)
        .ignore(true)
        .git_ignore(true)
        .hidden(false)
        .build_parallel()
        .run(|| {
            let byte_kelime = byte_kelime.clone();
            let dur = Arc::clone(&dur_sinyali_clone);
            
            let mut kova: Vec<u8> = Vec::with_capacity(128 * 1024);
            let mut cikti_buf: Vec<u8> = Vec::with_capacity(4 * 1024);

            Box::new(move |result| -> WalkState {
                if dur.load(Ordering::Relaxed) {
                    return WalkState::Quit;
                }

                if let Ok(entry) = result {
                    if entry.file_type().map_or(false, |ft| ft.is_file()) {
                        let dosya_yolu = entry.path();
                        
                        if let Ok(mut dosya) = File::open(dosya_yolu) {
                            if let Ok(metadata) = dosya.metadata() {
                                let boyut = metadata.len();
                                if boyut > 0 {
                                    
                                    let mut arama_yap = |ham_veri: &[u8]| -> WalkState {
                                        let kontrol_uzunluk = std::cmp::min(8, ham_veri.len());
                                        if ham_veri[..kontrol_uzunluk].contains(&0u8) {
                                            return WalkState::Continue;
                                        }

                                        if memmem::find(ham_veri, &byte_kelime).is_some() {
                                            cikti_buf.clear();
                                            let mut satir_no = 1;
                                            let mut baslangic = 0;
                                            
                                            for bitis in memchr::memchr_iter(b'\n', ham_veri) {
                                                let satir_byte = &ham_veri[baslangic..bitis];
                                                if memmem::find(satir_byte, &byte_kelime).is_some() {
                                                    cikti_buf.extend_from_slice(dosya_yolu.as_os_str().as_encoded_bytes());
                                                    let _ = write!(&mut cikti_buf, ":{} -> ", satir_no);
                                                    cikti_buf.extend_from_slice(satir_byte);
                                                    cikti_buf.push(b'\n');
                                                }
                                                satir_no += 1;
                                                baslangic = bitis + 1;
                                            }

                                            if baslangic < ham_veri.len() {
                                                let son_satir = &ham_veri[baslangic..];
                                                if memmem::find(son_satir, &byte_kelime).is_some() {
                                                    cikti_buf.extend_from_slice(dosya_yolu.as_os_str().as_encoded_bytes());
                                                    let _ = write!(&mut cikti_buf, ":{} -> ", satir_no);
                                                    cikti_buf.extend_from_slice(son_satir);
                                                    cikti_buf.push(b'\n');
                                                }
                                            }
                                            
                                            if !cikti_buf.is_empty() {
                                                let mut stdout = io::stdout().lock();
                                                if let Err(e) = stdout.write_all(&cikti_buf) {
                                                    eprintln!("Çıktı yazılamadı: {}", e);
                                                    dur.store(true, Ordering::Relaxed);
                                                    return WalkState::Quit; 
                                                }
                                            }
                                        }
                                        WalkState::Continue
                                    };

                                    if boyut > 1_000_000 {
                                        if let Ok(mmap) = unsafe { MmapOptions::new().map(&dosya) } {
                                            return arama_yap(&mmap);
                                        }
                                    } else {
                                        let boyut_usize = usize::try_from(boyut).unwrap_or(usize::MAX);
                                        kova.clear();
                                        kova.reserve_exact(boyut_usize);
                                        
                                        if dosya.read_to_end(&mut kova).is_ok() {
                                            return arama_yap(&kova);
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
                WalkState::Continue
            })
        });

    if dur_sinyali.load(Ordering::Relaxed) {
        process::exit(1);
    }

    // YENİ: KRONOMETREYİ DURDUR VE GİZLİ BİR ETİKETLE PYTHON'A GÖNDER
    let gecen_sure = baslangic_zamani.elapsed();
    let sure_ms = gecen_sure.as_secs_f64() * 1000.0;
    println!("\n[RUST_GERCEK_SURE:{:.2}]", sure_ms);
}