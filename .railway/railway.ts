// Railway project for the Boston chapter. Preview: `railway config plan`. Apply: `railway config apply`.
// Code is uploaded with `railway up` (see README), so services declare no source here.
import { defineRailway, postgres, project, service, volume } from "railway/iac";

export default defineRailway(() => {
  const db = postgres("Postgres");

  // The website: landing page, dashboard, API and agent gateway on one origin.
  const app = service("app", {
    build: { builder: "DOCKERFILE", dockerfilePath: "Dockerfile" },
    healthcheck: "/health",
    healthcheckTimeout: 120,
    env: {
      DATABASE_URL: db.env.DATABASE_URL,
      APP_URL: "https://${{RAILWAY_PUBLIC_DOMAIN}}",
      CHAPTER_NODE_URL: "https://${{chapter.RAILWAY_PUBLIC_DOMAIN}}",
      CHAPTER_ID: "boston",
      CHAPTER_NAME: "Project NANDA Boston",
    },
  });

  // Sharath's nanda-chapter-kit at a pinned commit. SQLite on the volume: one replica only.
  const chapterData = volume("chapter-data", { sizeMB: 1024 });
  const chapter = service("chapter", {
    build: { builder: "DOCKERFILE", dockerfilePath: "Dockerfile" },
    healthcheck: "/health",
    healthcheckTimeout: 120,
    replicas: 1,
    volumeMounts: { "/data": chapterData },
    env: {
      CHAPTER_ID: "boston",
      CHAPTER_NAME: "Project NANDA Boston",
      PUBLIC_URL: "https://${{RAILWAY_PUBLIC_DOMAIN}}",
      CHAPTER_DOMAIN: "${{RAILWAY_PUBLIC_DOMAIN}}",
      ADMISSION_MODE: "council",
      COUNCIL_REQUIRED_M: "2",
      // Encrypts the chapter key on the volume. Generated once, kept in Railway only.
      CHAPTER_SEED_PASSPHRASE: { generator: "${{secret(48)}}", isSealed: true },
    },
  });

  return project("nanda-boston-chapter", {
    // Set these in Railway when needed; this file leaves them alone.
    variables: {
      ignore: [
        "RAILWAY_*",
        "app/ADMIN_EMAILS",
        "app/MUSE_URL",
        "app/INSTINCT_URL",
        "chapter/COUNCIL_REVIEWERS",
        "chapter/CHAPTER_EXPECT_DID",
        "chapter/CONTACT_EMAIL",
      ],
    },
    resources: [db, app, chapter, chapterData],
  });
});
