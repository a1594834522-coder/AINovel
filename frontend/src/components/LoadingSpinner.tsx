export default function LoadingSpinner({ text = '加载中...' }: { text?: string }) {
  return (
    <div className="p-4 text-gray-600 animate-pulse">{text}</div>
  );
}

