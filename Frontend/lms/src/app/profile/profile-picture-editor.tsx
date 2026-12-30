"use client";

import { useRef, useState } from "react";
import { UserAvatar } from "@/components/user-avatar";
import { updateProfilePicture } from "../account/actions";
import styles from "./profile.module.css";

const MAX_FILE_MB = 2.5;
const MAX_FILE = MAX_FILE_MB * 1_000_000;
const SIZE = 320;

async function preparePicture(file: File) {
  if (file.size > MAX_FILE) {
    throw new Error(`Your picture is too large. Choose one no larger than ${MAX_FILE_MB} MB.`);
  }
  if (!["image/jpeg", "image/png", "image/webp"].includes(file.type)) {
    throw new Error("Choose a JPEG, PNG, or WebP image.");
  }
  const url = URL.createObjectURL(file);
  try {
    const image = new window.Image();
    image.src = url;
    await image.decode();
    if (!image.naturalWidth || !image.naturalHeight || image.naturalWidth * image.naturalHeight > 40_000_000) {
      throw new Error("Choose a smaller image.");
    }
    const canvas = document.createElement("canvas");
    canvas.width = canvas.height = SIZE;
    const context = canvas.getContext("2d");
    if (!context) throw new Error("Your browser could not resize this picture.");
    const side = Math.min(image.naturalWidth, image.naturalHeight);
    context.fillStyle = "white";
    context.fillRect(0, 0, SIZE, SIZE);
    context.drawImage(image, (image.naturalWidth - side) / 2, (image.naturalHeight - side) / 2,
      side, side, 0, 0, SIZE, SIZE);
    return canvas.toDataURL("image/jpeg", .86);
  } finally {
    URL.revokeObjectURL(url);
  }
}

export function ProfilePictureEditor({ name, version }: { name: string; version?: string | null }) {
  const input = useRef<HTMLInputElement>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState<{ message: string; error?: boolean } | null>(null);

  async function selectPicture(file: File | undefined) {
    if (!file) return;
    setResult(null);
    setBusy(true);
    try {
      setPreview(await preparePicture(file));
    } catch (error) {
      setResult({ error: true, message: error instanceof Error ? error.message : "Could not read this image." });
    } finally {
      setBusy(false);
    }
  }

  async function savePicture(data: string | null) {
    setBusy(true);
    setResult(null);
    try {
      const next = await updateProfilePicture(data ? data.split(",")[1] : null);
      setResult(next);
      if (!next.error) setPreview(null);
    } catch {
      setResult({ error: true, message: "Could not save your picture. Try again." });
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className={styles.pictureSetting}>
      <UserAvatar name={name} version={version} preview={preview} className={styles.picturePreview} />
      <div className={styles.pictureControls}>
        <span className={styles.settingLabel}>Profile picture</span>
        <p className={styles.meta}>Visible on your profile and public forum posts. JPEG, PNG or WebP, up to {MAX_FILE_MB} MB.</p>
        <input ref={input} type="file" accept="image/jpeg,image/png,image/webp" hidden
          aria-label="Select profile picture" disabled={busy}
          onChange={(event) => {
            const file = event.currentTarget.files?.[0];
            event.currentTarget.value = "";
            void selectPicture(file);
          }} />
        <div className={styles.pictureActions}>
          <button type="button" disabled={busy} onClick={() => input.current?.click()}>
            {version || preview ? "Change picture" : "Upload picture"}
          </button>
          {preview ? <>
            <button type="button" className={styles.savePicture} disabled={busy} onClick={() => void savePicture(preview)}>Save</button>
            <button type="button" disabled={busy} onClick={() => { setPreview(null); setResult(null); }}>Cancel</button>
          </> : version && <button type="button" disabled={busy} onClick={() => void savePicture(null)}>Remove</button>}
        </div>
        {busy && <p className={styles.meta} role="status">Processing picture…</p>}
        {result && <p role={result.error ? "alert" : "status"} className={result.error ? styles.settingsError : styles.settingsSuccess}>{result.message}</p>}
      </div>
    </div>
  );
}
