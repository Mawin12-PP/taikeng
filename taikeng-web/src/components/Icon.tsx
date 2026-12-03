import {
  Map, TrainFront, Music, Tag, Image, SpellCheck, BookOpen, Languages, Flag, Compass, Landmark, Link, MapPin, Route,
  Grid3x3, Mic, Bot, Layers, BadgeCheck, ZoomIn, Palette, PaintBucket, Type, Volume2, Shuffle, Headphones, Blocks,
  MessagesSquare, Equal, Braces, Search, Shapes, AudioLines, House, Gamepad2, CalendarDays, Trophy, User, Coins, X,
  Check, Lightbulb, SkipForward, Play, ArrowRight, ChevronLeft, ChevronRight, ChevronUp, ChevronDown, ArrowUpDown, Timer, Swords, Settings, RotateCcw, Lock,
  Undo2, Delete, Hourglass, Flame, Volume1, CircleAlert, Sparkles, Clock, Medal, Target, Rewind, VolumeX,
  Clapperboard, PersonStanding, Smartphone, Hand, Star, Heart, Dice5, Users, Tv, Plus, Minus, Wrench, FlaskConical, Globe, Calculator, Utensils, Film, Cpu, HeartPulse, PawPrint, Rocket, Brush, Briefcase, ScrollText, Crown, LayoutGrid,
} from 'lucide-react'
import type { SVGProps } from 'react'

const MAP: Record<string, React.ComponentType<any>> = {
  map: Map, train: TrainFront, music: Music, tag: Tag, image: Image, spell: SpellCheck, book: BookOpen,
  languages: Languages, flag: Flag, compass: Compass, landmark: Landmark, link: Link, 'map-pin': MapPin, route: Route,
  grid: Grid3x3, mic: Mic, bot: Bot, layers: Layers, badge: BadgeCheck, 'zoom-in': ZoomIn, palette: Palette,
  swatch: PaintBucket, type: Type, volume: Volume2, shuffle: Shuffle, headphones: Headphones, blocks: Blocks,
  messages: MessagesSquare, equal: Equal, braces: Braces, search: Search, shapes: Shapes, 'audio-lines': AudioLines,
  home: House, game: Gamepad2, calendar: CalendarDays, trophy: Trophy, user: User, coins: Coins, x: X, check: Check,
  bulb: Lightbulb, skip: SkipForward, play: Play, 'arrow-right': ArrowRight, back: ChevronLeft, next: ChevronRight, up: ChevronUp, down: ChevronDown, swap: ArrowUpDown,
  timer: Timer, swords: Swords, settings: Settings, replay: RotateCcw, lock: Lock, undo: Undo2, delete: Delete,
  hourglass: Hourglass, flame: Flame, volume1: Volume1, alert: CircleAlert, sparkles: Sparkles, clock: Clock,
  medal: Medal, target: Target, rewind: Rewind, 'volume-x': VolumeX,
  clapperboard: Clapperboard, 'person-standing': PersonStanding, phone: Smartphone, hand: Hand,
  star: Star, heart: Heart, dice: Dice5, users: Users, tv: Tv, plus: Plus, minus: Minus, wrench: Wrench, flask: FlaskConical, globe: Globe, calculator: Calculator, utensils: Utensils, film: Film, cpu: Cpu, 'heart-pulse': HeartPulse, paw: PawPrint, rocket: Rocket, brush: Brush, briefcase: Briefcase, scroll: ScrollText, crown: Crown, board: LayoutGrid,
}

export function Icon({ name, size = 18, ...rest }: { name: string; size?: number } & SVGProps<SVGSVGElement>) {
  const C = MAP[name] ?? Sparkles
  return <C width={size} height={size} strokeWidth={2} aria-hidden {...(rest as any)} />
}
