---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c3
commit: 3bece30f28e49284e6676ef7c22849b6c97119c8
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-18
---
# Review de segurança: v049-mescla-automatica-c3 (E1.2760, PR 1586, revalidação da volta 3)

Delta lido (`forge-check parecer delta`): `91fb3d84..3bece30f`; no domínio, `bin/forge-fechar` (`parecer_aprovado_puro` agora carrega o `forge-check` ao lado e usa `documentos` e `ler_frontmatter`) e `tests/test_fechar_automatico.py`; fora, as duas specs de `tests/mutantes/`. As rodadas anteriores ficam no git.

Afrouxamento real: não. Frente à develop, o `--disparo` só ganha paradas no 3c; sem a opção nada muda.

Gatilhos: controle da fábrica (portão de merge em `bin/forge-fechar`), mescla automática na develop.

Estado da rodada anterior: A3 resolvido (só a raiz da pasta, sem README nem `_*`, pelo `documentos` do forge-check; S1 com `bugs/` e com `_modelo.md` agora para com rc=1, sem merge). A4 resolvido (CRLF e brancos como o forge-check, pelo `textos_da_arvore` e `ler_frontmatter`; S2 e S3 agora param com rc=1, sem merge).

## Achados
- A5 (bloqueante) bin/forge-fechar:2648 · o filtro usa `ler_frontmatter`, não o `validar_documento` do forge-check pr, que ignora `contrato: 0` (bin/forge-check:313). Um aprovado `contrato: 0` mais novo, invisível ao pr e ao `docs`, vence o vigente com aceite ou riscos-aceitos e mescla (S4).

## Sondas
- S4 · harness de tests/test_fechar_automatico.py: docs/qa/x.md com aceite_usuario sim, bugs_medios 1, data 2026-12-18, e docs/qa/z.md aprovado com `contrato: 0`, data 2026-12-19; --disparo · espera: rc=1, sem merge · obtido: rc=0, 1 merge (idem em docs/security/ com riscos-aceitos)

## Detalhe dos achados
**A5.** Evidência: `bin/forge-fechar:2648` (pula só `campos is None`, pedido ou branch diferentes) contra `bin/forge-check:313-314` (`contrato: 0` devolve `None` sem violação; para o z.md da S4, `validar_documento` devolve `(None, [])`) e `:2375-2376` (o `forge-check pr` só junta aos candidatos o que o `validar_documento` devolve, e `pareceres_divergentes` só vê esses). Mesma família de A3 (conjunto de candidatos maior que o do pr). Caminho: um autor ou portão (engano ou injeção) grava `docs/<pasta>/<qualquer>.md` com `contrato: 0`, `branch:`, `pedido:`, `parecer: aprovado` e data mais nova; o passo 1 e o `forge-check docs` não o veem nem acusam divergência, e o RB5 o escolhe no lugar do vigente: mescla automática do que o dono mandou ao merge manual (RB5, CA8, CA9). Severidade: média. Correção mínima: no laço do Python, escolher pelos campos do `fc.validar_documento(rel, texto)` (pular quando ele devolve `None`, como o pr), mantendo os erros de `ler_frontmatter` para a chave repetida; ou pular `campos.get("contrato") == "0"`. Teste: S4 nas três pastas, cada um parando; mutante pela guarda. Esforço P. Dono: `devops-engineer`.

Conferido sem achado no delta: o `forge-check` carregado é o de `$(dirname "$eu")` (o do Forge em uso, nunca o do head do PR), com `python3 -I` e nome de módulo próprio (o `__main__` de `bin/forge-check:14034` não roda); exceção, tipo sem contrato ou forge-check ausente saem com rc!=0 e o `die` do 3c (falha fechada); a ordem `sorted(..., key=a[:2])` é a mesma do pr; nome de arquivo com quebra de linha só pode acrescentar linhas `escolhido`, `campo`, `erro` ou `semfm`, e todas levam ao `die` (valor de várias linhas não casa `aprovado`, `#0`, `nao` nem `0`); o `semfm` só para (falha fechada); os dois `die` da releitura saíram porque o texto é lido uma vez, sem janela entre escolha e leitura.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head `3bece30f`: CI, Catraca e Obsoletas concluídos com sucesso; no head atual `fb40170d` (só o parecer de review depois), mutação das duas specs, bateria, catraca e instalação verdes e partes da suíte pendentes. Rodado localmente: `tests/test_fechar_automatico.py` (61 verdes) e as sondas S1 a S4. Varredura de segredos e de workflow ausentes do PATH (lacuna; o delta não toca workflow nem segredo).
