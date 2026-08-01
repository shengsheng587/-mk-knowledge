import { marked } from 'marked'
import hljs from 'highlight.js'
import createKatexExtension from 'marked-katex-extension'

let headingCounter = 0

// 自定义 heading 渲染：添加递增 id（供大纲跳转）
const renderer = {
  heading(text, level) {
    headingCounter += 1
    return `<h${level} id="mk-heading-${headingCounter}">${text}</h${level}>`
  },
}

marked.use({ renderer })

// KaTeX 扩展：支持 $...$ 行内公式 和 $$...$$ 块级公式
const katexExtension = createKatexExtension({
  throwOnError: false,
  strict: false,
  output: 'html',
})

marked.use(katexExtension)

marked.setOptions({
  highlight(code, lang) {
    if (lang && hljs.getLanguage(lang)) {
      try {
        return hljs.highlight(code, { language: lang }).value
      } catch {
        return code
      }
    }
    return code
  },
  breaks: true,
  gfm: true,
})

/**
 * 将 Markdown 渲染为 HTML（支持代码高亮 + KaTeX + 标题锚点 + [[双链]]）
 */
export function renderMarkdown(content) {
  if (!content) return ''
  headingCounter = 0
  try {
    // 把 [[笔记名]] 或 [[笔记名#区块]] 转换为 wiki 链接
    const withLinks = content.replace(
      /\[\[([^\]\n]+)\]\]/g,
      (m, name) => {
        // 支持块级引用：[[笔记名#区块标题]]
        const [noteName, anchor] = name.split('#')
        const clean = noteName.replace(/[*_`]/g, '').trim()
        const encoded = encodeURIComponent(clean)
        if (anchor && anchor.trim()) {
          const anchorEncoded = encodeURIComponent(anchor.trim().replace(/[*_`]/g, ''))
          return `<span class="wikilink" data-wikilink="${encoded}" data-anchor="${anchorEncoded}" title="引用区块：${anchor.trim()}">${clean}<sup class="wikilink-anchor">#</sup></span>`
        }
        return `<span class="wikilink" data-wikilink="${encoded}">${clean}</span>`
      }
    )
    return marked.parse(withLinks)
  } catch (e) {
    console.error('Markdown 渲染失败:', e)
    return content
  }
}

/**
 * 从 Markdown 内容提取大纲（标题层级），id 与渲染结果一致
 * @returns {Array<{level:number, title:string, id:string}>}
 */
export function extractOutline(content) {
  if (!content) return []
  const outline = []
  let counter = 0
  for (const line of content.split('\n')) {
    const m = line.match(/^(#{1,6})\s+(.+)$/)
    if (m) {
      counter += 1
      outline.push({
        level: m[1].length,
        title: m[2].replace(/[*_`]/g, '').trim(),
        id: `mk-heading-${counter}`,
      })
    }
  }
  return outline
}
