"use client"

import { useState, useEffect } from "react"
import { useAuth } from "@/context/auth-context"
import { useRouter } from "next/navigation"
import { toast } from "react-hot-toast"
import type { Course } from "@/lib/types"
import { Progress } from "@/components/ui/progress"
import { Button } from "@/components/ui/button"
import Link from "next/link"
import { Loader2, BookOpen, AlertCircle, ArrowRight } from "lucide-react"
import api from "@/lib/api"

const PAGE_SIZE = 24

export function CourseList() {
  const { user, isLoadingAuth, token } = useAuth()
  const router = useRouter()
  const [difficulty, setDifficulty] = useState("")
  const [page, setPage] = useState(0)
  const [total, setTotal] = useState(0)
  const [courses, setCourses] = useState<Course[]>([])
  const [isLoadingCourses, setIsLoadingCourses] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!isLoadingAuth && !user) {
      toast.error("Please login to view courses.")
      router.push("/")
      return
    }
    if (!user) return

    const controller = new AbortController()
    const fetchCourses = async () => {
      setIsLoadingCourses(true)
      setError(null)
      try {
        const response = await api.get<Course[]>("/api/courses", {
          signal: controller.signal,
          params: { limit: PAGE_SIZE, skip: page * PAGE_SIZE, difficulty: difficulty || undefined },
        })
        if (controller.signal.aborted) return
        setCourses(response.data)
        setTotal(Number(response.headers["x-total-count"]) || response.data.length)
      } catch (err: any) {
        if (controller.signal.aborted) return
        const msg =
          err.code === "ERR_NETWORK"
            ? "Cannot reach the backend server. Make sure it is running."
            : err.response?.data?.message || "Failed to load courses."
        setError(msg)
        toast.error(msg)
      } finally {
        if (!controller.signal.aborted) setIsLoadingCourses(false)
      }
    }

    void fetchCourses()
    return () => controller.abort()
  }, [user, isLoadingAuth, router, token, difficulty, page])

  if (isLoadingAuth || isLoadingCourses) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[calc(100vh-56px)] gap-3">
        <Loader2 className="h-7 w-7 animate-spin text-primary" />
        <span className="text-sm text-muted-foreground">Loading courses…</span>
      </div>
    )
  }

  if (error) {
    return (
      <div className="container py-16 text-center">
        <AlertCircle className="h-10 w-10 text-destructive mx-auto mb-4" />
        <p className="text-sm text-muted-foreground max-w-sm mx-auto">{error}</p>
      </div>
    )
  }

  return (
    <div className="container py-10">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-foreground">Courses</h1>
        <p className="mt-1 text-sm text-muted-foreground">{total} course{total !== 1 ? "s" : ""} available</p>
      </div>

      <label className="mb-5 flex items-center gap-3 text-sm">
        Difficulty
        <select
          className="rounded-md border border-input bg-background px-3 py-2"
          value={difficulty}
          onChange={event => { setDifficulty(event.target.value); setPage(0) }}
        >
          <option value="">All levels</option>
          <option value="beginner">Beginner</option>
          <option value="intermediate">Intermediate</option>
          <option value="advanced">Advanced</option>
        </select>
      </label>
      {!courses.length && <p className="text-muted-foreground">No courses match this filter.</p>}

      <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
        {courses.map((course) => (
          <div
            key={course.id}
            className="group flex flex-col rounded-xl border border-border bg-card transition-shadow hover:shadow-md"
          >
            <div className="flex flex-col flex-1 p-5 gap-4">
              <div className="flex-1">
                <div className="flex items-center gap-2 mb-2">
                  <span className="text-xs font-medium text-primary bg-primary/10 px-2 py-0.5 rounded-md">
                    {course.subject}
                  </span>
                  {course.completed && (
                    <span className="text-xs font-medium text-emerald-600 dark:text-emerald-400">
                      Completed
                    </span>
                  )}
                </div>
                <h2 className="font-semibold text-card-foreground leading-snug line-clamp-2">
                  {course.title}
                </h2>
                <p className="mt-2 text-sm text-muted-foreground line-clamp-3 leading-relaxed">
                  {course.description}
                </p>
              </div>

              {/* Progress */}
              <div className="space-y-1.5">
                <div className="flex items-center justify-between text-xs text-muted-foreground">
                  <span>Progress</span>
                  <span className="font-medium text-foreground">{course.progress ?? 0}%</span>
                </div>
                <Progress value={course.progress ?? 0} className="h-1.5" />
              </div>

              <Link href={`/courses/${course.id}`} className="mt-auto">
                <Button variant="outline" className="w-full gap-2 group-hover:bg-primary group-hover:text-primary-foreground group-hover:border-primary transition-colors">
                  View Course
                  <ArrowRight className="h-3.5 w-3.5" />
                </Button>
              </Link>
            </div>
          </div>
        ))}
      </div>
      {total > PAGE_SIZE && (
        <nav aria-label="Course pages" className="mt-6 flex items-center gap-3">
          <Button variant="outline" disabled={page === 0} onClick={() => setPage(page - 1)}>Previous</Button>
          <span>Page {page + 1} of {Math.ceil(total / PAGE_SIZE)}</span>
          <Button variant="outline" disabled={(page + 1) * PAGE_SIZE >= total} onClick={() => setPage(page + 1)}>Next</Button>
        </nav>
      )}
    </div>
  )
}
