import { formatDate } from "./data";
import styles from "./forum.module.css";

export function ForumAuthor({ name, date }: { name: string; date: string }) {
  const initial = Array.from(name.trim())[0]?.toUpperCase() || "?";

  return (
    <p className={`${styles.meta} ${styles.authorLine}`}>
      <span className={styles.authorAvatar} aria-hidden="true">{initial}</span>
      <span><strong>{name}</strong> · <time dateTime={date}>{formatDate(date)}</time></span>
    </p>
  );
}
