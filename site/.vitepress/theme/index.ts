import DefaultTheme from 'vitepress/theme'
import ReaderLayout from './ReaderLayout.vue'
import '../../../ai-family-handbook/resources/widgets/family-widgets.css'
import './custom.css'

export default {
  extends: DefaultTheme,
  Layout: ReaderLayout
}
