$ErrorActionPreference = 'Stop'

$base = 'http://127.0.0.1:8002'

$studentPayload = @'
{
  "full_name": "John Smith",
  "email": "john.smith@university.edu",
  "learning_style": "Visual",
  "engagement_score": 0.67,
  "risk_level": "low"
}
'@

$student = Invoke-RestMethod -Method Post -Uri "$base/api/students/" -ContentType 'application/json' -Body $studentPayload

$studentId = $student.id

$postPayload = @"
{
  "student_id": $studentId,
  "title": "Question about the assignment",
  "content": "I'm struggling to understand the concept of linear regression. Could someone explain how the slope is calculated? I've watched the video twice but I'm still confused about the mathematics behind it."
}
"@

$post = Invoke-RestMethod -Method Post -Uri "$base/api/posts/" -ContentType 'application/json' -Body $postPayload
$postId = $post.id

$analyzed = Invoke-RestMethod -Method Post -Uri "$base/api/posts/$postId/analyze"
$interventions = Invoke-RestMethod -Method Post -Uri "$base/api/students/$studentId/generate_interventions"
$metrics = Invoke-RestMethod -Uri "$base/api/analytics/metrics"

$summary = [pscustomobject]@{
  student = $student
  post = $post
  analyzed = $analyzed
  interventions = $interventions
  metrics = $metrics
}
$summary | ConvertTo-Json -Depth 8
