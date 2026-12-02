export type EducationRecord = {
  degree: string;
  school: string;
  completed: string;
  focus?: string;
};

export const education: EducationRecord[] = [
  {
    degree: "Master of Science in Software Engineering",
    focus: "AI Engineering",
    school: "Western Governors University",
    completed: "November 2026",
  },
  {
    degree: "Bachelor of Science in Software Engineering",
    school: "Western Governors University",
    completed: "July 2026",
  },
  {
    degree: "Associate of Applied Science in Information Technology",
    focus: "Software Programming",
    school: "Brightpoint Community College",
    completed: "2023",
  },
];
