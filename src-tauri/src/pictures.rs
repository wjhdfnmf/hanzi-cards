//! Pictures for the cards, shown while studying (Settings › Studying › Pictures).
//!
//! They come in packs: a zip with `index.json` and one WebP file per picture. A pack is unpacked
//! into "pictures/" in the app-data folder, away from the cards database, so the database, its
//! backups and what LINK sends stay small, and removing the pictures touches no card.
//!
//! A picture belongs to a word (its characters and pinyin), not to a card: copies of a word in
//! several decks share it, and a word added later finds its picture already there.

use crate::cards::pinyin_key;
use crate::error::{AppError, AppResult};
use serde::{Deserialize, Serialize};
use std::collections::HashMap;
use std::io::Read;
use std::path::{Path, PathBuf};
use std::sync::Mutex;

/// The pack format this version reads.
const FORMAT: u32 = 1;
const INDEX: &str = "index.json";
const MAX_INDEX: u64 = 32 * 1024 * 1024;
const MAX_PICTURE: u64 = 2 * 1024 * 1024;
const MAX_PICTURES: usize = 100_000;

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
struct Index {
    format: u32,
    pictures: Vec<Picture>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
struct Picture {
    hanzi: String,
    pinyin: String,
    /// 16 hex digits and ".webp" (the start of the file's SHA-256).
    file: String,
    /// "object", "scene" or "abstract": how plainly it shows the word.
    #[serde(default)]
    kind: String,
}

#[derive(Debug, Clone, Default, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct Status {
    pub count: usize,
    pub bytes: u64,
}

type Files = HashMap<(String, String), String>;
/// Which file is which word's, kept after the first look (a full index is a megabyte or more).
static KNOWN: Mutex<Option<(PathBuf, Files)>> = Mutex::new(None);

fn forget() {
    *KNOWN.lock().unwrap_or_else(|e| e.into_inner()) = None;
}

fn dir(app_data: &Path) -> PathBuf {
    app_data.join("pictures")
}

fn key(hanzi: &str, pinyin: &str) -> (String, String) {
    (hanzi.trim().to_string(), pinyin_key(pinyin))
}

/// The only names a pack may use, so that none can lead out of the folder.
fn good_name(file: &str) -> bool {
    file.strip_suffix(".webp").is_some_and(|s| s.len() == 16 && s.bytes().all(|b| matches!(b, b'0'..=b'9' | b'a'..=b'f')))
}

fn is_webp(b: &[u8]) -> bool {
    b.len() > 12 && &b[..4] == b"RIFF" && &b[8..12] == b"WEBP"
}

fn read_index(app_data: &Path) -> AppResult<Index> {
    let path = dir(app_data).join(INDEX);
    if !path.is_file() {
        return Ok(Index { format: FORMAT, pictures: Vec::new() });
    }
    parse(&crate::input::read_file(&path, MAX_INDEX)?)
}

fn parse(json: &[u8]) -> AppResult<Index> {
    let index: Index = serde_json::from_slice(json).map_err(|e| AppError::msg(format!("The list of pictures can't be read: {e}")))?;
    if index.format > FORMAT {
        return Err(AppError::msg("These pictures are for a newer version of Hanzi Cards. Update the app first."));
    }
    if index.pictures.len() > MAX_PICTURES || index.pictures.iter().any(|p| !good_name(&p.file)) {
        return Err(AppError::msg("The list of pictures isn't valid."));
    }
    Ok(index)
}

pub fn status(app_data: &Path) -> AppResult<Status> {
    let index = read_index(app_data)?;
    let files: std::collections::HashSet<&str> = index.pictures.iter().map(|p| p.file.as_str()).collect();
    let d = dir(app_data);
    let bytes = files.iter().filter_map(|f| std::fs::metadata(d.join(f)).ok()).map(|m| m.len()).sum();
    Ok(Status { count: index.pictures.len(), bytes })
}

/// A file from a pack, at most `max` bytes unpacked.
fn entry(zip: &mut zip::ZipArchive<std::fs::File>, name: &str, max: u64) -> AppResult<Vec<u8>> {
    let file = zip.by_name(name).map_err(|_| AppError::msg(format!("This isn't a complete picture pack: {name} is missing.")))?;
    let mut bytes = Vec::new();
    file.take(max + 1).read_to_end(&mut bytes)?;
    if bytes.len() as u64 > max {
        return Err(AppError::msg(format!("{name} in this picture pack is too large.")));
    }
    Ok(bytes)
}

/// Add a pack to the pictures already here (a word in both gets the pack's). Returns how many
/// pictures the pack had. The list is written last: a pack that fails half-way changes nothing.
pub fn import(app_data: &Path, pack: &Path) -> AppResult<usize> {
    let mut zip = zip::ZipArchive::new(std::fs::File::open(pack)?).map_err(|_| AppError::msg("This file isn't a picture pack."))?;
    let new = parse(&entry(&mut zip, INDEX, MAX_INDEX)?)?;
    let mut index = read_index(app_data)?;
    let d = dir(app_data);
    std::fs::create_dir_all(&d)?;
    for p in &new.pictures {
        let bytes = entry(&mut zip, &p.file, MAX_PICTURE)?;
        if !is_webp(&bytes) {
            return Err(AppError::msg(format!("{} in this picture pack isn't a WebP picture.", p.file)));
        }
        std::fs::write(d.join(&p.file), bytes)?;
    }
    let mut at: HashMap<_, _> = index.pictures.iter().enumerate().map(|(i, p)| (key(&p.hanzi, &p.pinyin), i)).collect();
    let mut dropped = Vec::new();
    let count = new.pictures.len();
    for p in new.pictures {
        match at.entry(key(&p.hanzi, &p.pinyin)) {
            std::collections::hash_map::Entry::Occupied(e) => dropped.push(std::mem::replace(&mut index.pictures[*e.get()], p).file),
            std::collections::hash_map::Entry::Vacant(e) => {
                e.insert(index.pictures.len());
                index.pictures.push(p);
            }
        }
    }
    let part = d.join("index.part");
    let json = serde_json::to_vec(&index).map_err(|e| AppError::msg(e.to_string()))?;
    std::fs::write(&part, json)?;
    std::fs::rename(&part, d.join(INDEX))?;
    forget();
    // pictures no word uses any more
    let used: std::collections::HashSet<&str> = index.pictures.iter().map(|p| p.file.as_str()).collect();
    for f in dropped.iter().filter(|f| !used.contains(f.as_str())) {
        let _ = std::fs::remove_file(d.join(f));
    }
    Ok(count)
}

/// A word's picture (`None` when it has none).
pub fn read(app_data: &Path, hanzi: &str, pinyin: &str) -> AppResult<Option<Vec<u8>>> {
    let d = dir(app_data);
    let file = {
        let mut known = KNOWN.lock().unwrap_or_else(|e| e.into_inner());
        if known.as_ref().is_none_or(|(at, _)| *at != d) {
            let files = read_index(app_data)?.pictures.into_iter().map(|p| (key(&p.hanzi, &p.pinyin), p.file)).collect();
            *known = Some((d.clone(), files));
        }
        known.as_ref().and_then(|(_, files)| files.get(&key(hanzi, pinyin)).cloned())
    };
    let Some(path) = file.map(|f| d.join(f)).filter(|p| p.is_file()) else { return Ok(None) };
    Ok(Some(crate::input::read_file(&path, MAX_PICTURE)?))
}

pub fn remove(app_data: &Path) -> AppResult<()> {
    forget();
    let d = dir(app_data);
    if d.exists() {
        std::fs::remove_dir_all(d)?;
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::io::Write;

    const A: &str = "00000000000000aa.webp";
    const B: &str = "00000000000000bb.webp";

    fn webp(n: u8) -> Vec<u8> {
        [b"RIFF\0\0\0\0WEBP".as_slice(), &[n]].concat()
    }

    fn pack(path: &Path, words: &[(&str, &str, &str)], files: &[(&str, Vec<u8>)]) {
        let mut z = zip::ZipWriter::new(std::fs::File::create(path).unwrap());
        let o = zip::write::SimpleFileOptions::default();
        let list: Vec<_> = words.iter().map(|(h, p, f)| serde_json::json!({"hanzi": h, "pinyin": p, "file": f})).collect();
        z.start_file(INDEX, o).unwrap();
        z.write_all(serde_json::json!({"format": 1, "pictures": list}).to_string().as_bytes()).unwrap();
        for (name, bytes) in files {
            z.start_file(*name, o).unwrap();
            z.write_all(bytes).unwrap();
        }
        z.finish().unwrap();
    }

    #[test]
    fn packs_in_and_out() {
        let tmp = std::env::temp_dir().join(format!("hc-pictures-{}", std::process::id()));
        std::fs::create_dir_all(&tmp).unwrap();
        let zip = tmp.join("pack.zip");
        assert_eq!(read(&tmp, "水", "shuǐ").unwrap(), None, "no pictures yet");

        pack(&zip, &[("水", "shuǐ", A), ("只", "zhī", A)], &[(A, webp(1))]);
        assert_eq!(import(&tmp, &zip).unwrap(), 2);
        assert_eq!(read(&tmp, "水", " Shuǐ").unwrap(), Some(webp(1)), "spacing and capitals don't matter");
        assert_eq!(read(&tmp, "只", "zhǐ").unwrap(), None, "another reading is another word");

        // a second pack adds to the first and replaces a word they share
        pack(&zip, &[("水", "shuǐ", B)], &[(B, webp(2))]);
        import(&tmp, &zip).unwrap();
        assert_eq!(read(&tmp, "水", "shuǐ").unwrap(), Some(webp(2)));
        assert_eq!(read(&tmp, "只", "zhī").unwrap(), Some(webp(1)), "still used, so still there");
        assert_eq!(status(&tmp).unwrap().count, 2);

        // bad packs change nothing
        for (word, files) in [
            (("火", "huǒ", "../../evil.webp"), vec![("../../evil.webp", webp(3))]),
            (("火", "huǒ", "00000000000000cc.webp"), vec![]),
            (("火", "huǒ", "00000000000000cc.webp"), vec![("00000000000000cc.webp", b"<html>".to_vec())]),
        ] {
            pack(&zip, &[word], &files);
            assert!(import(&tmp, &zip).is_err());
        }
        std::fs::write(&zip, b"not a zip").unwrap();
        assert!(import(&tmp, &zip).is_err());
        assert_eq!(status(&tmp).unwrap().count, 2);

        remove(&tmp).unwrap();
        assert_eq!(read(&tmp, "水", "shuǐ").unwrap(), None);
        let _ = std::fs::remove_dir_all(tmp);
    }
}
