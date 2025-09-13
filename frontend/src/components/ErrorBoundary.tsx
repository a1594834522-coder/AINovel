import { Component, ReactNode } from 'react';

type Props = { children: ReactNode };
type State = { hasError: boolean };

export class ErrorBoundary extends Component<Props, State> {
  state: State = { hasError: false };
  static getDerivedStateFromError() { return { hasError: true }; }
  componentDidCatch(err: any) { console.error(err); }
  render() {
    if (this.state.hasError) {
      return <div className="p-4 text-red-700">发生错误，请刷新页面重试。</div>;
    }
    return this.props.children;
  }
}

export default ErrorBoundary;

