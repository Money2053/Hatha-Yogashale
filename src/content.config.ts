import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';
const load = (name: string) => glob({ pattern: '**/*.md', base: `./src/content/${name}` });
const list = z.array(z.string()).default([]);
const refs = z.array(z.object({ text: z.string(), url: z.string().optional() })).default([]);
const level = z.enum(['beginner', 'intermediate', 'advanced']);
const base = { title: z.string(), summary: z.string(), draft: z.boolean().default(true) };
export const collections = {
  practices: defineCollection({ loader: load('practices'), schema: z.object({ ...base,
    sanskrit: z.string(), devanagari: z.string().optional(), category: z.enum(['asana', 'surya-namaskara', 'hatha-pradipika', 'ashtanga', 'pranayama', 'meditation', 'yoga-nidra', 'mudra', 'bandha']), nidra: z.number().optional(), group: z.string().optional(),
    level, order: z.number().default(999), minutes: z.number(), figure: z.string().optional(), figure2: z.string().optional(), image: z.string().optional(), video: z.string().optional(),
    position: z.string().optional(), steps: list, breathing: z.string().optional(), anatomy: z.string().optional(), duration: z.string().optional(),
    pattern: z.array(z.object({ label: z.string(), seconds: z.number() })).default([]), rounds: z.number().optional(), objectives: list, pronunciation: z.string().optional(), phases: z.array(z.number()).optional(), diagram: z.string().optional(),
    guide: z.object({ care: z.string(), setup: z.array(z.object({ say: z.string(), wait: z.number(), pose: z.string().optional(), view: z.enum(['front', 'side', 'back', 'hand', 'feet', 'head']).optional() })), exitPose: z.string().optional(), cues: list, exit: list, breaths: z.number(), sides: z.boolean().default(false), loop: z.array(z.object({ label: z.string(), seconds: z.number(), pose: z.string().optional(), breath: z.enum(['in', 'out', 'easy']).optional(), air: z.enum(['both', 'left', 'right', 'mouth']).optional(), quick: z.number().optional(), jaw: z.number().optional(), hum: z.number().optional() })).optional() }).optional(),
    verses: list, yogi: z.object({ keys: list, yaw: z.number().default(0), air: z.string().default('both'), breath: z.number().default(1), jaw: z.boolean().default(false), flip: z.boolean().default(false) }).optional(),
    alignment: list, benefits: list, precautions: list, modifications: list, mistakes: list,
    lessons: list, practices: list, references: refs, quiz: z.string().optional() }) }),
  lessons: defineCollection({ loader: load('lessons'), schema: z.object({ ...base,
    subject: z.string(), type: z.enum(['article', 'verse']), order: z.number().default(999), level, minutes: z.number(),
    chapter: z.number().optional(), diagram: z.string().optional(), image: z.string().optional(), video: z.string().optional(), audio: z.string().optional(), pdf: z.string().optional(),
    verse: z.object({ ref: z.string(), devanagari: z.string(), iast: z.string(), pronunciation: z.string().optional(), commentary: z.object({ author: z.string(), work: z.string(), iast: z.string(), devanagari: z.string().optional(), summary: z.string() }).optional(), words: z.array(z.object({ s: z.string(), m: z.string() })), translation: z.string(), note: z.string().optional() }).optional(),
    objectives: list, practical: z.string().optional(), example: z.string().optional(), practices: list, lessons: list, references: refs, quiz: z.string().optional() }) }),
  sequences: defineCollection({ loader: load('sequences'), schema: z.object({ ...base, minutes: z.number(), level, focus: z.string(), figure: z.string().optional(),
    steps: z.array(z.object({ practice: z.string().optional(), label: z.string(), seconds: z.number(), cue: z.string(), figure: z.string().optional() })) }) }),
  courses: defineCollection({ loader: load('courses'), schema: z.object({ ...base, category: z.enum(['beginner', 'intermediate', 'advanced', 'specialised']),
    duration: z.string(), format: z.string(), price: z.number().default(0), final: z.string().optional(), objectives: list, prerequisites: list, audience: list, outcomes: list, reflection: list,
    modules: z.array(z.object({ title: z.string(), items: z.array(z.object({ kind: z.enum(['lesson', 'practice', 'sequence', 'quiz']), ref: z.string() })) })) }) }),
  quizzes: defineCollection({ loader: load('quizzes'), schema: z.object({ title: z.string(), topic: z.string(), level, kind: z.enum(['quiz', 'chapter', 'module', 'final']).default('quiz'), draft: z.boolean().default(true),
    questions: z.array(z.object({ q: z.string(), options: z.array(z.string()), answer: z.number(), why: z.string() })) }) }),
};
