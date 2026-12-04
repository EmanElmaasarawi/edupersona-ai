import SpeakButton from '../common/SpeakButton.jsx';

export default function LessonContent({ section }) {
  return (
    <article className="content">
      <h2>{section.title}</h2>
      <SpeakButton text={`${section.title}. ${section.content}`} />
      <p>{section.content}</p>
    </article>
  );
}
