// AI 服务适配器 - 兼容 Gemini API
export class AIService {
  constructor(config) {
    this.apiKey = config.apiKey;
    this.model = config.model;
    this.disabled = config.disabled;
    this.baseUrl = 'https://generativelanguage.googleapis.com/v1beta';
  }

  async generateContent(prompt, options = {}) {
    if (this.disabled || !this.apiKey) {
      return {
        success: false,
        message: 'AI service disabled or API key not provided',
        content: null
      };
    }

    try {
      const response = await fetch(`${this.baseUrl}/models/${this.model}:generateContent?key=${this.apiKey}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          contents: [{
            parts: [{ text: prompt }]
          }],
          generationConfig: {
            temperature: options.temperature || 0.7,
            topK: options.topK || 40,
            topP: options.topP || 0.95,
            maxOutputTokens: options.maxTokens || 2048,
          }
        })
      });

      if (!response.ok) {
        throw new Error(`API request failed: ${response.status} ${response.statusText}`);
      }

      const data = await response.json();
      
      if (data.candidates && data.candidates.length > 0) {
        return {
          success: true,
          content: data.candidates[0].content.parts[0].text,
          usage: data.usageMetadata
        };
      } else {
        throw new Error('No content generated');
      }
    } catch (error) {
      console.error('AI service error:', error);
      return {
        success: false,
        message: error.message,
        content: null
      };
    }
  }

  // 生成灵感
  async generateInspiration(category = 'general') {
    const prompt = `请为一个${category === 'general' ? '' : category}类型的小说创作提供一个灵感点子。要求：
1. 创意独特，避免陈词滥调
2. 具有发展潜力
3. 简洁明了，1-2句话

请直接返回灵感内容，不要包含其他解释。`;

    const result = await this.generateContent(prompt);
    return result;
  }

  // 生成大纲
  async generateOutline(title, genre = 'general') {
    const prompt = `请为小说《${title}》创作一个详细的大纲。类型：${genre}

要求包含以下要素：
1. 故事背景设定
2. 主要角色介绍
3. 情节发展脉络（开端、发展、高潮、结局）
4. 主题思想

请以JSON格式返回，包含字段：background, characters, plot, theme`;

    const result = await this.generateContent(prompt);
    return result;
  }

  // 生成章节内容
  async generateChapter(outline, chapterNumber, totalChapters, style = 'normal') {
    const prompt = `请根据小说大纲生成第 ${chapterNumber} 章内容（共 ${totalChapters} 章）。

大纲概要：${outline}

写作要求：
1. 风格：${style}
2. 章节长度适中，800-1500字
3. 承上启下，符合整体情节发展
4. 生动有趣，吸引读者

请直接返回章节正文内容。`;

    const result = await this.generateContent(prompt);
    return result;
  }
}