import SpeakButton from '../common/SpeakButton.jsx';
import Citations from './Citations.jsx';

export default function AssistantMessage({ text, citations }) {
  return (
    <div className="message assistant">
      <p>{text}</p>
      <SpeakButton text={text} />
      <Citations items={citations} />
    </div>
  );
}
