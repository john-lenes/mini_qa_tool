"""
Test case generator service.

Uses keyword detection + template filling to produce Given/When/Then
test cases without any external LLM. The generator identifies the
primary action from the scenario description and selects the matching
template bank (login, search, form submission, CRUD, etc.).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal

from app.schemas.scenario import ScenarioCreate, TestCaseBase

# ──────────────────────────────────────────────
# Domain keyword → action mapping
# ──────────────────────────────────────────────

ACTION_KEYWORDS: dict[str, list[str]] = {
    "login": ["login", "logar", "entrar", "autenticar", "sign in", "signin", "log in"],
    "logout": ["logout", "sair", "deslogar", "sign out", "signout"],
    "register": [
        "register",
        "registrar",
        "cadastrar",
        "criar conta",
        "sign up",
        "signup",
    ],
    "search": ["buscar", "pesquisar", "search", "procurar", "filtrar"],
    "delete": ["deletar", "excluir", "remover", "apagar", "delete", "remove"],
    "update": ["atualizar", "editar", "modificar", "update", "edit", "alterar"],
    "create": ["criar", "adicionar", "inserir", "create", "add", "cadastrar"],
    "upload": ["upload", "enviar arquivo", "anexar", "importar"],
    "download": ["download", "baixar", "exportar"],
    "payment": ["pagar", "pagamento", "checkout", "comprar", "payment", "pay"],
    "submit": ["submeter", "enviar", "submit", "salvar"],
    "view": ["visualizar", "ver", "exibir", "listar", "view", "show", "display"],
    "permissions": ["permissão", "autorizar", "acesso", "permission", "authorize"],
    "password_reset": [
        "redefinir senha",
        "esqueci a senha",
        "reset password",
        "forgot password",
    ],
}

# ──────────────────────────────────────────────
# Template bank
# Each entry: (type, given_tpl, when_tpl, then_tpl)
# Placeholders: {title}, {description}, {context_note}
# ──────────────────────────────────────────────

@dataclass
class Template:
    type: Literal["happy_path", "edge_case", "negative"]
    given: str
    when: str
    then: str


TEMPLATES: dict[str, list[Template]] = {
    "login": [
        Template(
            "happy_path",
            "o usuário está na tela de login com credenciais válidas",
            "o usuário preenche email e senha corretos e clica em 'Entrar'",
            "o sistema autentica o usuário e redireciona para a página inicial",
        ),
        Template(
            "edge_case",
            "o usuário está na tela de login e possui credenciais com caracteres especiais",
            "o usuário preenche email contendo '+' e senha com símbolos e clica em 'Entrar'",
            "o sistema aceita as credenciais especiais e autentica com sucesso",
        ),
        Template(
            "negative",
            "o usuário está na tela de login",
            "o usuário preenche email válido e senha incorreta e clica em 'Entrar'",
            "o sistema exibe mensagem de erro 'Credenciais inválidas' e não autentica o usuário",
        ),
        Template(
            "negative",
            "o usuário está na tela de login sem internet",
            "o usuário tenta fazer login",
            "o sistema exibe mensagem de falha de conexão e mantém o usuário na tela de login",
        ),
    ],
    "logout": [
        Template(
            "happy_path",
            "o usuário está autenticado e na página inicial",
            "o usuário clica no botão 'Sair'",
            "o sistema encerra a sessão e redireciona para a tela de login",
        ),
        Template(
            "edge_case",
            "o usuário está autenticado e possui abas abertas em múltiplos navegadores",
            "o usuário realiza logout em uma das abas",
            "o sistema invalida a sessão em todas as abas ativas",
        ),
        Template(
            "negative",
            "o usuário já realizou logout",
            "o usuário tenta acessar uma rota protegida diretamente pela URL",
            "o sistema redireciona para a tela de login sem expor dados protegidos",
        ),
    ],
    "register": [
        Template(
            "happy_path",
            "o usuário está na tela de cadastro com dados válidos disponíveis",
            "o usuário preenche nome, email único e senha forte e clica em 'Cadastrar'",
            "o sistema cria a conta, envia email de confirmação e redireciona para onboarding",
        ),
        Template(
            "edge_case",
            "o usuário está na tela de cadastro",
            "o usuário tenta se cadastrar com email que já existe na base",
            "o sistema exibe mensagem 'Email já cadastrado' e não cria conta duplicada",
        ),
        Template(
            "negative",
            "o usuário está na tela de cadastro",
            "o usuário submete o formulário com campos obrigatórios em branco",
            "o sistema exibe validações em linha e impede o envio do formulário",
        ),
    ],
    "search": [
        Template(
            "happy_path",
            "o usuário está na página de busca",
            "o usuário digita um termo válido e pressiona Enter",
            "o sistema retorna resultados relevantes paginados em menos de 2 segundos",
        ),
        Template(
            "edge_case",
            "o usuário está na página de busca",
            "o usuário pesquisa com termo que não existe na base de dados",
            "o sistema exibe mensagem 'Nenhum resultado encontrado' com sugestões",
        ),
        Template(
            "negative",
            "o usuário está na página de busca",
            "o usuário envia uma query com script malicioso (XSS attempt)",
            "o sistema sanitiza a entrada e não executa o script, exibindo o texto como string",
        ),
        Template(
            "edge_case",
            "o usuário está na página de busca",
            "o usuário pesquisa com string vazia",
            "o sistema mantém a listagem padrão ou exibe instrução para digitar um termo",
        ),
    ],
    "delete": [
        Template(
            "happy_path",
            "o usuário está autenticado e visualiza um item do qual é proprietário",
            "o usuário clica em 'Excluir' e confirma no modal de confirmação",
            "o sistema remove o item, exibe notificação de sucesso e atualiza a lista",
        ),
        Template(
            "negative",
            "o usuário está autenticado mas não é proprietário do item",
            "o usuário tenta excluir o item de outro usuário via interface ou API",
            "o sistema retorna erro 403 Forbidden e o item não é removido",
        ),
        Template(
            "edge_case",
            "o usuário está na tela de exclusão",
            "o usuário abre o modal de confirmação e clica em 'Cancelar'",
            "o sistema fecha o modal e mantém o item intacto",
        ),
    ],
    "update": [
        Template(
            "happy_path",
            "o usuário está no formulário de edição com dados existentes carregados",
            "o usuário altera um campo e clica em 'Salvar'",
            "o sistema persiste as alterações e exibe confirmação de sucesso",
        ),
        Template(
            "edge_case",
            "o usuário está editando um registro",
            "o usuário submete o formulário sem alterar nenhum campo",
            "o sistema aceita ou avisa que nenhuma alteração foi detectada",
        ),
        Template(
            "negative",
            "o usuário está editando um registro",
            "o usuário preenche um campo com valor inválido e tenta salvar",
            "o sistema valida os dados, exibe mensagens de erro e não persiste dados inválidos",
        ),
    ],
    "create": [
        Template(
            "happy_path",
            "o usuário está no formulário de criação com todos os campos disponíveis",
            "o usuário preenche todos os campos obrigatórios com dados válidos e confirma",
            "o sistema persiste o novo registro e redireciona para a tela de detalhes",
        ),
        Template(
            "edge_case",
            "o usuário está no formulário de criação",
            "o usuário preenche campos com valores no limite máximo permitido",
            "o sistema aceita os valores limítrofes e cria o registro corretamente",
        ),
        Template(
            "negative",
            "o usuário está no formulário de criação",
            "o usuário tenta criar um registro com campos obrigatórios vazios",
            "o sistema exibe validações por campo e impede a criação até correção",
        ),
    ],
    "upload": [
        Template(
            "happy_path",
            "o usuário está na tela de upload com um arquivo válido selecionado",
            "o usuário seleciona um arquivo dentro do tamanho e formato permitido e confirma",
            "o sistema processa o arquivo, exibe progresso e confirma o upload com sucesso",
        ),
        Template(
            "edge_case",
            "o usuário está na tela de upload",
            "o usuário tenta enviar um arquivo no tamanho limite máximo permitido",
            "o sistema aceita o arquivo e completa o upload sem erros",
        ),
        Template(
            "negative",
            "o usuário está na tela de upload",
            "o usuário tenta enviar um arquivo com formato não suportado",
            "o sistema rejeita o arquivo, exibe mensagem com os formatos aceitos e não faz upload",
        ),
    ],
    "download": [
        Template(
            "happy_path",
            "o usuário está autenticado e visualiza um recurso disponível para download",
            "o usuário clica no botão 'Baixar'",
            "o sistema inicia o download do arquivo correto no formato esperado",
        ),
        Template(
            "negative",
            "o usuário não autenticado tenta acessar o endpoint de download diretamente",
            "o usuário faz requisição GET para a URL de download sem token",
            "o sistema retorna 401 Unauthorized e não fornece o arquivo",
        ),
    ],
    "payment": [
        Template(
            "happy_path",
            "o usuário tem itens no carrinho e está na tela de checkout com cartão válido",
            "o usuário preenche os dados do cartão e confirma o pagamento",
            "o sistema processa o pagamento, gera o pedido e envia comprovante por email",
        ),
        Template(
            "edge_case",
            "o usuário está no checkout",
            "o usuário tenta finalizar compra com carrinho vazio",
            "o sistema exibe aviso 'Carrinho vazio' e não prossegue com o pagamento",
        ),
        Template(
            "negative",
            "o usuário está no checkout com um cartão recusado",
            "o usuário preenche os dados do cartão inválido e confirma",
            "o sistema exibe mensagem de falha no pagamento, não cria o pedido e orienta o usuário",
        ),
    ],
    "submit": [
        Template(
            "happy_path",
            "o usuário preencheu todos os campos do formulário com dados válidos",
            "o usuário clica no botão de envio",
            "o sistema processa a submissão com sucesso e exibe mensagem de confirmação",
        ),
        Template(
            "edge_case",
            "o usuário preenche o formulário e clica em enviar",
            "o usuário clica duas vezes rapidamente no botão de envio",
            "o sistema previne dupla submissão e processa apenas uma vez",
        ),
        Template(
            "negative",
            "o usuário tenta submeter o formulário",
            "o usuário deixa campos obrigatórios em branco e clica em enviar",
            "o sistema bloqueia o envio e destaca os campos inválidos com mensagens de erro",
        ),
    ],
    "view": [
        Template(
            "happy_path",
            "o usuário está autenticado e acessa a listagem principal",
            "o usuário navega para a tela de detalhes de um item existente",
            "o sistema exibe todas as informações do item corretamente formatadas",
        ),
        Template(
            "edge_case",
            "o usuário acessa a listagem com muitos registros",
            "o usuário rola até o final da lista ou navega para última página",
            "o sistema pagina os resultados corretamente sem degradação de performance",
        ),
        Template(
            "negative",
            "o usuário tenta acessar um item inexistente",
            "o usuário navega para URL de um recurso com ID que não existe",
            "o sistema retorna página 404 com mensagem amigável",
        ),
    ],
    "permissions": [
        Template(
            "happy_path",
            "o administrador está na tela de gerenciamento de permissões",
            "o administrador atribui um papel a um usuário e confirma",
            "o sistema atualiza as permissões e o usuário passa a ter o novo acesso",
        ),
        Template(
            "negative",
            "um usuário sem privilégios de admin está autenticado",
            "o usuário tenta acessar a rota de administração diretamente",
            "o sistema retorna 403 Forbidden e redireciona para área permitida",
        ),
        Template(
            "edge_case",
            "o administrador está gerenciando permissões",
            "o administrador tenta revogar as próprias permissões de admin",
            "o sistema exibe aviso e impede a auto-revogação do último administrador",
        ),
    ],
    "password_reset": [
        Template(
            "happy_path",
            "o usuário não autenticado está na tela de recuperação de senha",
            "o usuário informa o email cadastrado e solicita redefinição",
            "o sistema envia email com link de redefinição válido por 1 hora",
        ),
        Template(
            "negative",
            "o usuário está na tela de recuperação de senha",
            "o usuário informa um email não cadastrado no sistema",
            "o sistema exibe mensagem genérica sem revelar se o email existe ou não",
        ),
        Template(
            "edge_case",
            "o usuário clicou no link de redefinição de senha",
            "o usuário tenta usar o link após o prazo de expiração",
            "o sistema invalida o token, exibe mensagem de link expirado e sugere nova solicitação",
        ),
    ],
    "generic": [
        Template(
            "happy_path",
            "o sistema está disponível e o usuário tem acesso válido",
            "o usuário executa a ação principal descrita no cenário com dados válidos",
            "o sistema processa a ação com sucesso e retorna feedback positivo ao usuário",
        ),
        Template(
            "edge_case",
            "o usuário está no contexto do cenário descrito",
            "o usuário executa a ação com dados no limite do aceito pelo sistema",
            "o sistema trata os valores limítrofes corretamente sem erros inesperados",
        ),
        Template(
            "negative",
            "o usuário está no contexto do cenário descrito",
            "o usuário tenta executar a ação com dados inválidos ou sem autorização",
            "o sistema rejeita a ação, exibe mensagem de erro clara e mantém estado consistente",
        ),
    ],
}


def _detect_action(text: str) -> str:
    """
    Detect the primary action from title/description.
    Returns an action key from TEMPLATES or 'generic'.
    """
    normalized = text.lower()
    for action, keywords in ACTION_KEYWORDS.items():
        if any(kw in normalized for kw in keywords):
            return action
    return "generic"


def _personalize(template_text: str, title: str, description: str, context: str) -> str:
    """
    Inject scenario-specific wording into template strings.
    Appends context note when available.
    """
    text = template_text
    # Append context as a qualifier when provided and not already present
    if context and context.strip() and context.strip().lower() not in text.lower():
        # Only add context note to 'given' clause to avoid redundancy
        pass  # context injected selectively in caller
    return text


def generate_test_cases(scenario: ScenarioCreate) -> list[TestCaseBase]:
    """
    Generate a list of TestCaseBase objects from a ScenarioCreate input.

    Strategy:
    1. Detect the primary action from title + description.
    2. Look up the matching template bank (or fall back to 'generic').
    3. Filter templates by the requested coverage_type.
    4. Personalize each template with scenario metadata.
    5. If the title/description contains enough specificity, prepend
       a context clause to the 'given' field.
    """
    combined_text = f"{scenario.title} {scenario.description}"
    action = _detect_action(combined_text)

    templates = TEMPLATES.get(action, TEMPLATES["generic"])

    # Filter by desired coverage type
    coverage = scenario.coverage_type
    if coverage != "all":
        filtered = [t for t in templates if t.type == coverage]
        # Always return at least one case; fall back to generic if no match
        if not filtered:
            filtered = [t for t in TEMPLATES["generic"] if t.type == coverage]
        templates = filtered

    # Build context qualifier for 'given' clause
    ctx_note = ""
    if scenario.context and scenario.context.strip():
        ctx_note = scenario.context.strip().rstrip(".")

    test_cases: list[TestCaseBase] = []
    for tpl in templates:
        given = tpl.given
        if ctx_note:
            given = f"{given} ({ctx_note})"

        test_cases.append(
            TestCaseBase(
                type=tpl.type,  # type: ignore[arg-type]
                given=given,
                when=tpl.when,
                then=tpl.then,
            )
        )

    return test_cases
