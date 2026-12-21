---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-brief-abertura-cobertura
commit: 08030e40bf2e2471abb282fb83d3c53a78bd5c2e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (PR 1617, BRIEF-ABERTURA-COBERTURA-ANTES)

Etapa E1.3061. Diff `b9d8ba9a..08030e40`: 3 arquivos, 4 linhas, só documentação (uma linha em `skills/checagem-do-brief/por-tema.md`, uma em `docs/engineering/brief-checklist.md`, o fragmento `changelog.d/v049-brief-abertura-cobertura.md`). Sem código, sem guarda nova: não há mutante a declarar nem teto H1 a medir.

## Achados
- A1 (recomendado) skills/checagem-do-brief/por-tema.md:11 · "com a pasta da cópia no comando": o forge-mutante não tem opção de pasta (só spec, --rev, --base); escreva que o comando roda com a cópia como diretório atual (cd ou git -C da cópia), para o brief não pedir argumento inexistente.

## Parecer
Aprovado.

- Escopo: faz o que E1.3056 pede, ajustado por E1.3060 (decisão técnica do time): a parte neutra (cobertura de mutantes antes do envio) fica na skill e a parte só do Forge (`python3 tests/catraca.py --modo regras` com `rc=0`) vai para a lista local `docs/engineering/brief-checklist.md`, que a `checagem-do-brief` lê por `quando:` (SKILL.md:21). A divisão é a correta pelo `R-NEUTRO`: a catraca não existe nos projetos.
- Consistência: as opções citadas existem (`forge-mutante --cobertura --base`, `tests/catraca.py --modo regras`, que é o padrão); o item novo da lista segue o formato da linha 3 do arquivo (`- [ ] <item> (quando: <tipo>) · <cartão>`); o fragmento de changelog descreve as duas partes.
- Afrouxamento: não há afrouxamento real. As duas linhas só acrescentam exigência ao brief de abertura de PR; nenhum trecho de `invariantes`, regra com ID ou arquivo de `PROTEGIDOS` sai ou perde força.
- Commits: dois, Conventional Commits em português, com o pedido e a etapa; o segundo corrige o primeiro (a catraca saiu da skill neutra).
- Regras "ferramenta": cito o CI (neutralidade e `test_modelos_projeto` na suíte), sem refazer.

- ci: 08030e40bf2e2471abb282fb83d3c53a78bd5c2e verde
gh pr checks 1617 em 2026-12-20: suíte 10/10, instalação, mutação (lista e diff), catraca (conferência), passos e verificações longas verdes; pendente só bateria (espera parecer).
