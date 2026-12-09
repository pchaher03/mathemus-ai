import FeedbackControls from "./FeedbackControls";
import MathText from "./MathText";

/** One turn in the conversation. Student turns are cards on the right; tutor turns read like notes. */
export default function Message({ message, onRate }) {
  if (message.role === "user") {
    return (
      <div className="flex justify-end">
        <div className="max-w-[85%] rounded-2xl rounded-br-md border border-line bg-surface px-4 py-2.5 text-[15px] leading-relaxed whitespace-pre-wrap text-ink">
          <MathText text={message.content} />
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-[90%]">
      <p className="mb-1.5 text-xs font-medium tracking-wider text-accent uppercase">Tutor</p>
      <div className="font-serif text-[17px] leading-relaxed whitespace-pre-wrap text-ink">
        <MathText text={message.content} />
      </div>
      <FeedbackControls message={message} onRate={onRate} />
    </div>
  );
}
