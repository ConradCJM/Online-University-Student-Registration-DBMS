export type Role = "student" | "admin";

export interface User {
  id: string;
  name: string;
  role: Role;
}

export interface Enrollment {
  courseId: string;
  courseName: string;
  sectionNumber: number;
  year: number;
  semester: string;
  status: "enrolled" | "waitlisted";
}

export interface AvailableSection {
  courseId: string;
  courseName: string;
  sectionNumber: number;
  year: number;
  semester: string;
  capacity: number;
  enrolledCount: number;
}

export interface Catalog {
  id: number;
  name: string;
}

export interface CourseRow {
  courseId: string;
  courseName: string;
  creditHours: number;
  department: string;
}
