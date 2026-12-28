# DRAMAFLOW mobile app (Expo)

This is the first React Native screen for Android and iOS. It calls the Next.js API.

1. Install Node.js and Expo tooling.
2. Run `npm install` inside `mobile/`.
3. Start the web/API app on your computer with `npm run dev`.
4. Change `API_URL` in `App.tsx` to your computer's LAN IP and port 3000 (not `localhost` on a physical phone).
5. Run `npx expo start` inside `mobile/` and open it with Expo Go.

The mobile app currently calls the story-planning endpoint. Authentication, persistent projects and real video rendering are follow-on integrations.
