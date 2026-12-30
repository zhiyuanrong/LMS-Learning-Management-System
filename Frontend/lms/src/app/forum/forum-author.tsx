import { formatDate } from "./data";
import { UserAvatar } from "@/components/user-avatar";
import styles from "./forum.module.css";

export function ForumAuthor({ name, date, avatarVersion }: { name: string; date: string; avatarVersion?: string | null }) {

  return (
    <p className={`${styles.meta} ${styles.authorLine}`}>
      <UserAvatar name={name} version={avatarVersion} className={styles.authorAvatar} />
      <span><strong>{name}</strong> · <time dateTime={date}>{formatDate(date)}</time></span>
    </p>
  );
}
