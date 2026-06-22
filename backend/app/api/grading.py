from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query

from sqlalchemy.orm import Session



from app.api.deps import require_teacher

from app.database import SessionLocal, get_db

from app.models.user import User

from app.schemas.grading import GradePaperResponse, PaperResultsOut

from app.services.grading_service import GradingEngineError, grade_paper, list_paper_results

from app.services.paper_access import get_paper_for_user



router = APIRouter(tags=["评阅"])





def _grade_paper_task(paper_id: int) -> None:

    db = SessionLocal()

    try:

        grade_paper(db, paper_id)

    finally:

        db.close()





@router.post("/papers/{paper_id}/grade", response_model=GradePaperResponse)

def grade_paper_api(

    paper_id: int,

    background_tasks: BackgroundTasks,

    sync: bool = Query(False, description="true 时同步评阅并等待完成"),

    db: Session = Depends(get_db),

    user: User = Depends(require_teacher),

):

    get_paper_for_user(db, paper_id, user)

    if sync:

        try:

            result = grade_paper(db, paper_id)

        except GradingEngineError as exc:

            raise HTTPException(400, str(exc)) from exc

        count = result["graded_count"]

        msg = (

            f"评阅完成，共 {count} 条作答"

            if count

            else "评阅已执行，但本试卷下没有可评阅的学生作答（请先批量导入答卷）"

        )

        return GradePaperResponse(

            paper_id=result["paper_id"],

            graded_count=count,

            message=msg,

        )

    background_tasks.add_task(_grade_paper_task, paper_id)

    return GradePaperResponse(

        paper_id=paper_id,

        graded_count=0,

        message="评阅任务已提交，请稍后刷新成绩",

    )





@router.get("/papers/{paper_id}/results", response_model=PaperResultsOut)

def paper_results(

    paper_id: int,

    db: Session = Depends(get_db),

    user: User = Depends(require_teacher),

):

    get_paper_for_user(db, paper_id, user)

    data = list_paper_results(db, paper_id)

    return PaperResultsOut(**data)

