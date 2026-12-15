---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-deps-modelo
commit: 331c11b0e388e65dd52257a7969170f750704c67
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049 (E1.2396, PR 1535, corte C6a do COPIA-LEVE-DISCO)

Primeira rodada, escopo completo: `92464bcc..331c11b0` (16 arquivos; `bin/forge-copia` +146/-1, `bin/forge-testes` 2/2, docs, specs de mutante e `tests/test_forge_copia_deps.py`). Desenho: `docs/arquitetura/copia-leve-disco.md` (Parte 2, "Na cópia (C6a)", e as linhas C6a da tabela de ataques), no repositório de controle.

## Achados
- A1 (recomendado) bin/forge-copia:337 · pnpm com importer em subpasta: o link do pnpm-lock é relativo ao importer e aqui é lido relativo à pasta do lockfile. Quase sempre recusa a chave (instala a própria), mas com o C5 em subpasta um caminho coincidente dá a árvore errada na chave. Resolver pelos importers do lock.
- A2 (recomendado) bin/forge-copia:428 · O desenho (Parte 2, "Onde fica o modelo") põe no C6a a conferência de que .forge/ está fora do git do projeto; o corte só lê .forge/deps e adia. Sem gatilho aqui, mas o C6b, que cria a pasta, precisa trazer o ignore; o arquiteto move a linha no desenho.
- A3 (recomendado) bin/forge-copia:321 · modelo_valido recusa `.` e `..` em `pasta`, mas aceita `..` em `config`; hoje falha fechado (lê pasta, OSError, instala a própria). Aplicar a mesma recusa nos dois por consistência.
- A4 (recomendado) bin/forge-copia:380 · O manifesto lê cada arquivo inteiro na memória (conteudo() faz f.read()) para o sha256; binário grande do node_modules (centenas de MB) pesa. Hash em blocos, com o mesmo O_NOFOLLOW.

## Sondas

## Parecer
**Aprovado.** O corte faz o que o desenho pede para o C6a: chave com lockfile, config, versão maior, plataforma, argv e árvore git das dependências locais (com `realpath` dentro da cópia); mesma montagem; `--reflink=always`; `.novo` criado por quem confere (tipo e inode); conferência do resultado na cópia contra a âncora, nunca contra o modelo; marca `.forge-deps`; rename; e, em qualquer falha, apaga só o `.novo` que criou, sem seguir link, avisa e instala a própria. Toda exceção dos passos cai no caminho da instalação própria (`do_modelo` captura `OSError` e `ValueError`; `instalar` recusa `modelo` malformado por `KeyError`/`TypeError`). Os 21 testes cobrem cada linha C6a da tabela de ataques com `cp` falso, sem rede e sem credencial herdada (AR-4). Ameaça de quem escreve no modelo e na âncora é do parecer da segurança (`R-SEGURANCA`), que entra no mesmo head.

**Arquivos fora da lista do brief (pedido do Jarvis):** os quatro da conferência e o `tests/test_testes_tocados.py` são necessários ao corte e entram no `- arquivos:` da volta.
- `bin/forge-testes`: o `MAPA` liga `bin/forge-copia` ao `test_forge_copia_deps`; sem ele o `--listar` não aponta o módulo novo, e os mutantes do item rodariam sem os testes que os matam.
- `tests/test_testes_tocados.py`: fixa o `MAPA`; mudar um sem o outro deixa a suíte vermelha.
- `docs/adr/0001-nucleo-neutro-e-pacotes-de-stack.md`: é o contrato do `instalar.json`; campo novo sem a ADR quebra a definição de pronto (documentação do contrato na mesma entrega).
- `stacks/node-react/instalar.json` e `stacks/node-react/pronto.md`: o `modelo` da node-react é o único consumidor do contrato (é o `node_modules` do desenho); sem ele o C6a é código sem uso. O `pronto.md` descreve ao projeto o comportamento novo da instalação. Efeito até o C7: cada cópia de projeto node roda `node --version` e avisa "sem modelo... instalo a própria", sem mudar o resultado.

**As 2 pendências declaradas pelo autor:**
- `.forge/deps` fora do ignore do `forge-init`: procede, e o desenho a atribui ao C6a (A2). Não bloqueia: este corte não cria nada em `.forge/deps`, só lê; o `ignorar_no_projeto` cobre só `.forge/wt`. Vira condição do C6b (cartão).
- link do pnpm relativo à pasta do lockfile: procede (A1). Na raiz, o caso típico (`link:../b` de `packages/a`) resolve fora da cópia e recusa a chave, falha fechada. O caso aberto exige subpasta (C5) e caminho coincidente versionado, e só pesa com `file:` (o `link:` vira link para a árvore da própria cópia, que o manifesto guarda pelo alvo). Sem sonda provando o caminho aberto, fica recomendado.

**Ferramentas (citadas, não refeitas):** mutação das 5 specs novas e das 3 realinhadas verde no CI (`mutação (specs do diff)`); `catraca (conferência)` verde (guardas e mutantes declarados); teto H1: o autor declara 150 linhas de código (145+1 em `bin/forge-copia`, 2+2 em `bin/forge-testes`), no limite, e o `forge-check pr` confere.

**Rodado à mão (só o afetado):** `tests/test_forge_copia_deps.py` 21 OK; `tests/test_testes_tocados.py` 245 OK (1 pulado); `tests/test_forge_copia.py` 170 OK; ambiente limpo (`env -i`, `python3 -I`).

**Commits:** 4, Conventional Commits em português, um propósito cada (feat, dois refactor de guarda e mutante, docs da stack).

- ci: 331c11b0e388e65dd52257a7969170f750704c67 verde
Run 49636931046 no head: suíte 10/10, instalação, mutação e catraca (conferência) verdes; pendente só `bateria (espera parecer)`.
