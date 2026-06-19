# Music Course Content Creation Guidelines

This project teaches music theory and creative live-coding with Strudel to beginners through interactive lessons with Manim animations suitable for YouTube content.

Follow the specialized guidelines for different content types:

- [Lesson content guidelines](./instructions/lesson-content.instructions.md) when creating or editing lesson MDX files
- [Animation creation guidelines](./instructions/animation-creation.instructions.md) when creating Manim animations
- [YouTube content guidelines](./instructions/youtube-content.instructions.md) when preparing lessons for video production

> **Operational note:** After any Astro edits (components, config, or MDX), rebuild the container so the updated client bundle is available (`docker compose build` or equivalent), then run `docker compose up -d <container name>` so the rebuilt image is actually running and the changes take effect.
