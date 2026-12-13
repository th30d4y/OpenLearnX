"use client"

import { useState, useEffect } from "react"
import { useAuth } from "@/context/auth-context"
import { useRouter } from "next/navigation"
import { toast } from "react-hot-toast"
import type { CodingProblem } from "@/lib/types"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import Link from "next/link"
import { Loader2, CheckCircle2 } from "lucide-react"
import api from "@/lib/api"

export function CodingProblemList() {
  const { user, isLoadingAuth, authMethod, token } = useAuth() // Check token for access
  const router = useRouter()
  const [problems, setProblems] = useState<CodingProblem[]>([])
  const [isLoadingProblems, setIsLoadingProblems] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [difficultyFilter, setDifficultyFilter] = useState<string>("All")

  useEffect(() => {
    if (!isLoadingAuth && !user) {
      // Allow MetaMask or email auth
      toast.error("Please login to view coding problems.")
      router.push("/")
      return
    }

    const fetchProblems = async () => {
      setIsLoadingProblems(true)
      setError(null)
      try {
        // --- ORIGINAL API CALL (UNCOMMENT WHEN BACKEND IS READY) ---
        const response = await api.get<CodingProblem[]>("/api/coding/problems")
        setProblems(response.data)
        // --- ORIGINAL API CALL (UNCOMMENT WHEN BACKEND IS READY) ---
      } catch (err: any) {
        console.error("Failed to fetch coding problems:", err)
        setError(err.response?.data?.message || "Failed to load coding problems.")
        toast.error(err.response?.data?.message || "Failed to load coding problems.")
      } finally {
        setIsLoadingProblems(false)
      }
    }

    if (user) {
      // Only fetch if user is logged in
      fetchProblems()
    }
  }, [user, isLoadingAuth, router, token])

  const getDifficultyColor = (difficulty: CodingProblem["difficulty"]) => {
    switch (difficulty) {
      case "Easy":
        return "bg-success text-white"
      case "Medium":
        return "bg-warning text-white"
      case "Hard":
        return "bg-destructive text-white"
      default:
        return "bg-gray-500 text-white"
    }
  }

  if (isLoadingAuth || isLoadingProblems) {
    return (
      <div className="flex justify-center items-center min-h-[calc(100vh-64px)]">
        <Loader2 className="h-8 w-8 animate-spin text-primary-purple" />
        <span className="ml-2 text-lg">Loading coding problems...</span>
      </div>
    )
  }

  if (error) {
    return (
      <div className="flex justify-center items-center min-h-[calc(100vh-64px)] text-red-500">
        <p>{error}</p>
      </div>
    )
  }

  if (problems.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[calc(100vh-64px)] text-gray-600 dark:text-gray-300">
        <p className="text-xl mb-4">No coding problems available yet.</p>
        <p>Check back later for new challenges!</p>
      </div>
    )
  }

  const difficulties = ["All", "Easy", "Medium", "Hard"]
  const visibleProblems =
    difficultyFilter === "All"
      ? problems
      : problems.filter((problem) => String(problem.difficulty).toLowerCase() === difficultyFilter.toLowerCase())

  return (
    <div className="container mx-auto py-8 px-4">
      <h1 className="text-3xl font-bold text-primary-purple mb-8 text-center">Coding Practice</h1>
      <div className="flex justify-center gap-2 mb-6" role="group" aria-label="Filter by difficulty">
        {difficulties.map((level) => (
          <Button
            key={level}
            type="button"
            size="sm"
            variant={difficultyFilter === level ? "default" : "outline"}
            aria-pressed={difficultyFilter === level}
            onClick={() => setDifficultyFilter(level)}
          >
            {level}
          </Button>
        ))}
      </div>
      {visibleProblems.length === 0 && (
        <p className="text-center text-gray-600 dark:text-gray-300 mb-6">No {difficultyFilter.toLowerCase()} problems yet.</p>
      )}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {visibleProblems.map((problem) => (
          <Card
            key={problem.id}
            className="bg-white shadow-md rounded-lg overflow-hidden dark:bg-gray-800 dark:text-gray-100"
          >
            <CardHeader>
              <div className="flex items-center justify-between mb-2">
                <CardTitle className="text-xl font-semibold">{problem.title}</CardTitle>
                {problem.solved && <CheckCircle2 className="h-6 w-6 text-success" />}
              </div>
              <CardDescription className="flex items-center gap-2">
                <Badge className={getDifficultyColor(problem.difficulty)}>{problem.difficulty}</Badge>
                <Badge variant="secondary">{problem.category}</Badge>
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <p className="text-gray-700 dark:text-gray-200 line-clamp-3">{problem.description}</p>
              <Link href={`/coding/${problem.id}`}>
                <Button className="w-full bg-primary-blue hover:bg-primary-blue/90 text-white">Solve Problem</Button>
              </Link>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  )
}
