import Link from "next/link"

export function CourseBreadcrumbs({ courseId, courseTitle, lessonTitle }: {
  courseId: string
  courseTitle: string
  lessonTitle?: string
}) {
  return (
    <nav aria-label="Breadcrumb" className="mb-3 text-sm text-muted-foreground">
      <ol className="flex flex-wrap items-center gap-2">
        <li><Link href="/courses" className="hover:underline">Courses</Link></li>
        <li aria-hidden="true">/</li>
        {lessonTitle ? (
          <>
            <li><Link href={`/courses/${encodeURIComponent(courseId)}`} className="hover:underline">{courseTitle}</Link></li>
            <li aria-hidden="true">/</li>
            <li aria-current="page">{lessonTitle}</li>
          </>
        ) : (
          <li aria-current="page">{courseTitle}</li>
        )}
      </ol>
    </nav>
  )
}
