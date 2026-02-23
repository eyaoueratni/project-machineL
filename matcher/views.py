from django.shortcuts import render
from .models import Resume, JobDescription, MatchingResult
from .utils import extract_text_from_pdf, preprocess_text, get_embeddings, cosine_similarity
from django.core.files.storage import FileSystemStorage

def resume_matcher(request):
    message = None
    top_resumes = None

    if request.method == "POST":
        job_description = request.POST.get("job_description")
        uploaded_files = request.FILES.getlist("resumes")

        if job_description and uploaded_files:
            # Save the job description
            job = JobDescription.objects.create(position_title="Uploaded Job", description=job_description)
            
            # Save resumes and extract text
            fs = FileSystemStorage()
            resumes = []
            for uploaded_file in uploaded_files:
                filename = fs.save(uploaded_file.name, uploaded_file)
                file_path = fs.path(filename)

                # Create Resume instance
                text = extract_text_from_pdf(file_path)
                resume = Resume.objects.create(candidate_name=uploaded_file.name, pdf_file=filename, skills=text)
                resumes.append(resume)
            
            # Compute embeddings and print debug info
            job_embedding = get_embeddings(preprocess_text(job.description)).flatten()
            print("Job embedding shape:", job_embedding.shape)

            results = []
            for resume in resumes:
                resume_embedding = get_embeddings(preprocess_text(resume.skills)).flatten()
                print(f"Resume ({resume.candidate_name}) embedding shape:", resume_embedding.shape)

                # Compute similarity
                similarity = cosine_similarity(job_embedding.reshape(1, -1), resume_embedding.reshape(1, -1))[0][0]
                MatchingResult.objects.create(job=job, resume=resume, similarity_score=similarity)
                results.append((resume.candidate_name, round(similarity, 2)))

            # Sort by similarity
            top_resumes = sorted(results, key=lambda x: x[1], reverse=True)
            message = "Résultats du matching :"
        else:
            message = "Veuillez fournir une description de poste et des fichiers CV."

    return render(request, "resume_matcher.html", {"message": message, "top_resumes": top_resumes})
