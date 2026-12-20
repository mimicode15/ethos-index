import { Limelight_400Regular, useFonts } from '@expo-google-fonts/limelight';
import { Tinos_400Regular, Tinos_700Bold } from '@expo-google-fonts/tinos';
import { Stack } from 'expo-router';
import * as SplashScreen from 'expo-splash-screen';
import { StatusBar } from 'expo-status-bar';
import { useEffect } from 'react';
import { colors, fonts } from '../src/theme';

SplashScreen.preventAutoHideAsync();

export default function RootLayout() {
  const [loaded, error] = useFonts({ Limelight_400Regular, Tinos_400Regular, Tinos_700Bold });

  useEffect(() => {
    if (loaded || error) SplashScreen.hideAsync();
  }, [loaded, error]);

  if (!loaded && !error) return null;

  return (
    <>
      <StatusBar style="dark" />
      <Stack
        screenOptions={{
          headerStyle: { backgroundColor: colors.cream },
          headerTintColor: colors.brown,
          headerTitleStyle: { fontFamily: fonts.display },
          contentStyle: { backgroundColor: colors.cream },
        }}
      >
        <Stack.Screen name="(tabs)" options={{ headerShown: false }} />
        <Stack.Screen name="brand/[id]" options={{ title: 'Scorecard' }} />
        <Stack.Screen name="methodology" options={{ title: 'How we score' }} />
      </Stack>
    </>
  );
}