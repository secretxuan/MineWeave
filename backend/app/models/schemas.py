from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    username: str


class UserCreate(UserBase):
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(UserBase):
    id: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# Workflow Schemas
class NodePosition(BaseModel):
    x: float
    y: float


class NodeData(BaseModel):
    label: str
    type: str
    config: Dict[str, Any] = Field(default_factory=dict)
    inputs: List[Dict[str, Any]] = Field(default_factory=list)
    outputs: List[Dict[str, Any]] = Field(default_factory=list)
    enabled: bool = True


class Node(BaseModel):
    id: str
    type: str
    position: NodePosition
    data: NodeData


class Edge(BaseModel):
    id: str
    source: str
    target: str
    sourceHandle: Optional[str] = None
    targetHandle: Optional[str] = None


class WorkflowGraph(BaseModel):
    nodes: List[Node]
    edges: List[Edge]


class WorkflowBase(BaseModel):
    name: str
    description: Optional[str] = None
    graph: Optional[WorkflowGraph] = None
    variables: Dict[str, Any] = Field(default_factory=dict)


class WorkflowCreate(WorkflowBase):
    pass


class WorkflowUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    graph: Optional[WorkflowGraph] = None
    variables: Optional[Dict[str, Any]] = None
    status: Optional[str] = None


class WorkflowResponse(WorkflowBase):
    id: str
    owner_id: str
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Workflow Execution Schemas
class WorkflowExecuteRequest(BaseModel):
    input_data: Dict[str, Any] = Field(default_factory=dict)
    debug: bool = False


class WorkflowExecuteResponse(BaseModel):
    execution_id: str
    status: str
    output_data: Optional[Dict[str, Any]] = None
    execution_log: Optional[List[Dict[str, Any]]] = None
    error_message: Optional[str] = None


# Knowledge Base Schemas
class KnowledgeBaseBase(BaseModel):
    name: str
    description: Optional[str] = None
    embedding_model: str = "text-embedding-ada-002"
    chunk_size: int = 500
    chunk_overlap: int = 50


class KnowledgeBaseCreate(KnowledgeBaseBase):
    pass


class KnowledgeBaseResponse(KnowledgeBaseBase):
    id: str
    owner_id: str
    documents_count: int = 0
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DocumentResponse(BaseModel):
    id: str
    knowledge_base_id: str
    filename: str
    file_type: str
    file_size: int
    chunks_count: int
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class KnowledgeSearchRequest(BaseModel):
    query: str
    top_k: int = 5
    score_threshold: float = 0.7


class KnowledgeSearchResult(BaseModel):
    content: str
    score: float
    metadata: Dict[str, Any] = Field(default_factory=dict)


class KnowledgeSearchResponse(BaseModel):
    results: List[KnowledgeSearchResult]


# App Schemas
class AppBase(BaseModel):
    name: str
    description: Optional[str] = None
    workflow_id: str
    app_type: str = "chat"


class AppCreate(AppBase):
    pass


class AppResponse(AppBase):
    id: str
    owner_id: str
    api_key: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AppChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    variables: Dict[str, Any] = Field(default_factory=dict)


class AppChatResponse(BaseModel):
    content: str
    session_id: str


# Model Provider Schemas
class ModelProviderBase(BaseModel):
    name: str
    display_name: str
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    config: Dict[str, Any] = Field(default_factory=dict)


class ModelProviderCreate(ModelProviderBase):
    pass


class ModelProviderResponse(ModelProviderBase):
    id: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True
