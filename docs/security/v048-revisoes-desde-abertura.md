---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-revisoes-desde-abertura
commit: 1e4638c8d268927b7e7972b67c05d2c08a88be77
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (revisões desde a abertura, PR 1090, 1ª rodada, E14.973)

- ci: 1e4638c8d268927b7e7972b67c05d2c08a88be77 verde

## Gatilhos
Gatilhos: controles do Forge (skill do Jarvis `skills/fluxo-do-pedido/SKILL.md`, invariantes em `tests/config.json`)

## Parecer
Aprovado. Lido só o diff contra a develop (Base-sha 8ed2ca2a): `skills/fluxo-do-pedido/SKILL.md`, `tests/config.json` (um invariante a mais, nenhum removido) e o fragmento `changelog.d/`. Nada muda em `bin/`, `hooks/`, `.githooks/`, `.github/` nem `docs/regras/`.

**Parecer antigo em head novo.** A frase nova (`skills/fluxo-do-pedido/SKILL.md:29`) só antecipa a leitura de desenho e critérios; não cria parecer na abertura nem mexe no portão. A validade segue pela regra do domínio (`docs/regras/R-REVIEW.md:17`) e pelo `commit_vale` (`bin/forge-check:965`), que este PR não toca. Sonda local, numa cópia descartável: parecer de segurança preso ao primeiro commit da branch (237ee3ef) com o head em 1e4638c8; `forge-check pr v048 --base origin/develop` respondeu `desatualizado: skills/fluxo-do-pedido/SKILL.md mudou depois do parecer; peça novo parecer` (R-SEGURANCA). Começar cedo não deixa o parecer velho valer.

**Compactação.** Cada corte conferido contra a develop:
- "movido inteiro e sem mudar palavra" (linha 8) e "Movido inteiro da skill `falar-com-o-dono`" (antes da linha 34) eram nota de origem, não regra; a regra da diretriz 25 ficou na linha 8, e a nota passaria a ser falsa com este próprio diff.
- "Demanda com interface" virou "Interface" (linha 18): o gatilho do `ux-designer` não estreita.
- "Versão com 20 itens (diretriz 34)" virou "Versão (diretriz 34)" (linha 45): os 20 itens, quem marca e o aviso seguem na frase; o invariante "## Versão com 20 itens" é de `skills/trabalho-em-paralelo/ritmo-e-corte.md`, intacto.
- Passo 4 igual à develop (o 1e4638c8 devolveu o trecho que o mutante M9 confere).
Nenhum trecho removido é citado por teste, invariante, hook ou `bin/` (busca nas pastas `tests/`, `bin/`, `hooks/`, `agents/`, `skills/`).

**Escrita fora do hook.** O texto novo só manda ler ("lendo desenho e critérios"); não nomeia pasta nem manda papel gravar. O registro do passo 1 segue do Jarvis em `docs/pedidos/`, como na develop; o modelo de ameaças da segurança, quando houver, fica em `docs/security/`, pasta do papel pelo hook `conformidade` (`agents/security-engineer.md`, Limites).

Observação sem achado (já registrada pelo review como A1 de lá): "head final" na linha 29 se lê como o head do código revisado; o portão usa o `commit:` = Revisar-sha (`docs/regras/R-REVIEW.md:17`), mais estrito que qualquer outra leitura, sem caminho de abuso.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do head 1e4638c8 verde (run 46580711520, todas as partes). Sem segredo, dependência ou workflow no diff; gitleaks, zizmor e actionlint não se aplicam.
