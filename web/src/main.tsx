import '@oki/ui/assistant-elements/fonts.css';
import '@oki/agent-chat/styles.css';
import './styles/globals.css';
import { applyChatTheme } from '@oki/agent-chat';
import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { ChatScreen } from './features/chat/components/ChatScreen';

const scheme = window.matchMedia('(prefers-color-scheme: dark)');
const syncTheme = () => applyChatTheme(document.documentElement, scheme.matches ? 'dark' : 'light');
syncTheme();
scheme.addEventListener('change', syncTheme);

const root = document.getElementById('root');
if (root) createRoot(root).render(<StrictMode><ChatScreen /></StrictMode>);
