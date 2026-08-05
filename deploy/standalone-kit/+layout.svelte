<script lang="ts">
    import { base } from "$app/paths";
    import toc from "./standalone-toc";
    import "../app.css";

    let { children } = $props();
</script>

<svelte:head>
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <meta name="description" content="Hugging Face 深度强化学习课程非官方中文翻译" />
</svelte:head>

<header class="sticky top-0 z-50 h-16 border-b border-gray-200 bg-white/95 backdrop-blur dark:border-gray-800 dark:bg-gray-950/95">
    <div class="mx-auto flex h-full max-w-[1800px] items-center gap-5 px-4 lg:px-6">
        <a class="flex shrink-0 items-center gap-2 font-semibold text-gray-900 no-underline dark:text-white" href="/">
            <span class="text-2xl" aria-hidden="true">🤗</span>
            <span class="hidden sm:inline">Hugging Face</span>
        </a>
        <div class="h-5 w-px bg-gray-200 dark:bg-gray-700"></div>
        <a class="truncate font-semibold text-gray-800 no-underline dark:text-gray-100" href="{base}/unit0/introduction">
            深度强化学习课程 · 中文版
        </a>
        <nav class="ml-auto hidden items-center gap-5 text-sm text-gray-600 md:flex dark:text-gray-300">
            <a class="hover:text-gray-950 dark:hover:text-white" href="{base}/unit0/introduction">课程首页</a>
            <a class="hover:text-gray-950 dark:hover:text-white" href="https://github.com/FeFHOG/deep-rl-class-cn">GitHub</a>
            <a class="hover:text-gray-950 dark:hover:text-white" href="https://huggingface.co/deep-rl-course/unit0/introduction">英文原版</a>
        </nav>
    </div>
</header>

<div class="mx-auto flex max-w-[1800px] items-start">
    <aside class="sticky top-16 hidden h-[calc(100vh-4rem)] w-[290px] shrink-0 overflow-y-auto border-r border-gray-200 bg-white px-4 py-5 lg:block dark:border-gray-800 dark:bg-gray-950">
        <div class="mb-4 rounded-lg border border-yellow-200 bg-yellow-50 p-3 text-xs leading-5 text-yellow-900 dark:border-yellow-900 dark:bg-yellow-950/30 dark:text-yellow-100">
            非官方简体中文翻译。课程及代码版权归 Hugging Face 与原作者所有。
        </div>
        <nav aria-label="课程目录" class="space-y-1">
            {#each toc as section}
                {#if section.local}
                    <a
                        class="block rounded-md py-1.5 pl-3 pr-2 text-sm leading-5 text-gray-600 no-underline hover:bg-gray-100 hover:text-gray-950 dark:text-gray-400 dark:hover:bg-gray-900 dark:hover:text-white"
                        href="{base}/{section.local}">{section.title}</a
                    >
                {:else}
                    <div class="mt-5 border-t border-gray-100 pt-4 text-sm font-semibold leading-5 text-gray-900 first:mt-0 first:border-0 first:pt-0 dark:border-gray-800 dark:text-gray-100">
                        {section.title}
                    </div>
                {/if}
            {/each}
        </nav>
    </aside>

    <main class="min-w-0 flex-1 px-4 py-8 sm:px-7 xl:px-10">
        <article class="prose prose-doc dark:prose-light relative mx-auto max-w-4xl break-words">
            {@render children?.()}
        </article>
    </main>

    <aside class="sticky top-16 hidden h-[calc(100vh-4rem)] w-[255px] shrink-0 border-l border-gray-200 px-5 py-7 2xl:block dark:border-gray-800">
        <h2 class="mb-3 text-sm font-semibold text-gray-900 dark:text-gray-100">关于本翻译</h2>
        <p class="text-sm leading-6 text-gray-500 dark:text-gray-400">
            中文正文、quiz 和 notebook 已完成结构校验；技术术语与固定缩写按课程约定保留英文。
        </p>
        <div class="mt-5 flex flex-col gap-2 text-sm">
            <a class="rounded-md border border-gray-200 px-3 py-2 text-center no-underline hover:bg-gray-50 dark:border-gray-700 dark:hover:bg-gray-900" href="https://github.com/FeFHOG/deep-rl-class-cn">查看中文仓库</a>
            <a class="rounded-md border border-gray-200 px-3 py-2 text-center no-underline hover:bg-gray-50 dark:border-gray-700 dark:hover:bg-gray-900" href="https://github.com/huggingface/deep-rl-class">查看上游项目</a>
        </div>
    </aside>
</div>
