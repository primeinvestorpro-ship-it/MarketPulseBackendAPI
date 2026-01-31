import type { CapacitorConfig } from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'com.marketpulse.app',
  appName: 'MarketPulse',
  webDir: 'out',
  server: {
    androidScheme: 'https'
  }
};

export default config;
