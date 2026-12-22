---
tipo: revisao-devops
contrato: 1
pedido: release-0.50.5
branch: melhoria/release-0.50.5
commit: 8e91fd51e247d6f048ca93662f72fda4f8cc83d9
parecer: reprovado
revisor: forge:devops-engineer
data: 2026-12-22
---
# Review de devops: release-0.50.5

## Achados
- A5 (bloqueante) bin/forge-check:13620 · repositório git dentro de projeto marcado, sem .forge/versao próprio: com atraso provado no cache do projeto, a 0.50.4 responde atrasada e a 0.50.5 responde ok sem aviso (#1641). A trava de versão some ao atualizar.
- A1 (recomendado) templates/projeto/.claude/settings.json:39 · projeto novo na 0.50.5 não recebe as duas entradas do denyWrite e, com .forge/versao 0.50.5, não roda a migração; falta o dono aplicar v049-trecho-deny-write.patch, com nova migração para quem nascer antes.
- A2 (recomendado) bin/forge-changelog:40 · CAMINHOS_DE_GUARDA não tem migrations/ nem scripts/: release que só endurece por migração ou atalho poderia sair marcada sem guarda. Incluir antes de algum leitor usar a marca.
- A3 (recomendado) .github/workflows/release.yml:87 · o ruleset de tags cobre só refs/tags/v*; a ref sem-guarda/* pode ser criada, movida ou apagada por quem tem escrita. Propor ao dono estender o ruleset antes de algum leitor usar a marca.
- A4 (recomendado) .github/workflows/release.yml:1 · actionlint e zizmor ausentes na estação; o workflow mudou e só teve a validação de YAML e a leitura. Instalar por scripts/preparar-estacao.sh.

## Detalhes
Reprovado por A5. Julgado o conjunto de `origin/main` (3d635469, igual à tag v0.50.4) até o commit da marca. Nada em `Dockerfile*`, `compose*` ou IaC. A5 é defeito provado na atualização dos projetos; a publicação e a volta não têm achado bloqueante.

- ci: 8e91fd51e247d6f048ca93662f72fda4f8cc83d9 verde

Lido por `gh pr checks 1667`: suíte 3.12 partes 1 a 10, teto de pulados, mutação (lista e specs do diff), instalação de ponta a ponta, bateria (pareceres, passos, python 3.14, verificações longas, suíte verde), árvore já provada, catraca e conferência: todos pass. Na primeira leitura só `bateria (espera parecer)` estava pendente. Os `skipping` são jobs de push na develop e a cobertura informativa.

### VD-3 em repositório dentro do projeto (A5)
A review e o QA apontaram o caso; reproduzi antes de corrigir este parecer, que na primeira publicação dava o #1641 como aperto. Sonda: projeto com `.forge/versao`, cache `versao-nova` defasado (0.50.4 para 0.52.0) e um `git init` numa subpasta. Chamada de `comparar_com_o_cache_do_projeto` na subpasta: v0.50.4 devolve `atrasada`; o commit da marca devolve `ok` com texto vazio. Na raiz do projeto as duas devolvem `atrasada`. A correção e o teste são do autor do #1641; depois vêm nova marca e revalidação.

### Release (`release.yml`, PR 1652)
- É o único workflow no diff. O `permissions` não muda (`contents: write` no job `release`), nenhuma ação nova, nenhum contexto interpolado no `run`, nada escreve na `main` (`R-MAIN`), sem custo novo (`R-CUSTO`).
- A 0.50.5 não ganha a marca: a primeira linha das notas não é `Guarda: não`, e o passo sai com 0 depois de publicar.
- Não há ref `sem-guarda/*` no origin, então a conferência de marca preexistente não deixa o job vermelho nesta release.
- Se o `POST` da marca falhar depois do `gh release create`, o rerun sai no "já existe" e a marca não é criada. O lado é o conservador (a versão trava a sessão como hoje).
- A marca ainda não solta nada: `prova_de_sessao_em_curso` não tem chamador.

### Atualização da 0.50.4 para a 0.50.5
- Migração ensaiada em projeto descartável com o settings do modelo da v0.50.4: acrescenta as duas entradas ao fim do `denyWrite`; a segunda execução não muda nada. `tests/test_migracao_0_50_5.py` e `tests/test_versoes_marca_sem_guarda.py`: 49 testes, OK.
- A migração é executável, idempotente, recusa link simbólico e não altera JSON ilegível. O sandbox pode negar a escrita no settings dentro da sessão; o LEIA manda rodar `forge atualizar` no terminal.
- Atalhos: a passada de fundo `varrer --apagar --entregues` só roda em plugin instalado, com a fila não vazia e com as guardas de autor retomável presentes; `FORGE_LIMPEZA=0` desliga. A criação automática da espera de dependências segue desligada, como na 0.50.4.

### Volta à 0.50.4
- O caminho é uma versão nova que reverte (o cliente sobe para a maior tag); não há migração de dado a desfazer.
- As duas entradas do `denyWrite` e o arquivo `abertura` podem ficar: a 0.50.4 ignora o `abertura`, lê o `versao-nova` com `{}` como em dia e ignora as chaves novas (`patch_sem_guarda`, `briefs` em `autores`). Onde o `versao-nova` não existir e o sandbox deixar um arquivo vazio, a 0.50.4 avisa "versão não conferida" e não bloqueia. Esta parte é leitura de código, sem ensaio.

### Interação entre os PRs
- `pesado.py --rodada` e `bin/forge_semaforo.py` saem do mesmo plugin, com os códigos de saída vindos do módulo.
- O hook `doutor` faz as duas consultas de rede dentro do mesmo `LIMITE_REDE`.
- `tests/catraca.py`, `tests/config.json`, `docs/regras/`, `.githooks/`, `hooks/hooks.json` e `templates/` não mudam contra a main.

afrouxamento real: sim

Um afrouxamento, não declarado no CHANGELOG nem no PR de origem. PRs com o rótulo `afrouxa-regra` posteriores à v0.50.4:

| PR | Item | Natureza | Regra afrouxada |
|---|---|---|---|
| 1635 | `forge-check pr`, lote L1: confere cada documento do diff no estrito e aceita o slug da branch como o pedido dos pareceres dela | aperta; o slug só troca o argumento, a conferência dos pareceres é a mesma | nenhuma |
| 1641 | VD-3 acha a prova onde o doutor a grava | aperta na cópia e no clone; solta o bloqueio no repositório dentro do projeto (A5) | VD-3, a trava de versão atrasada do `forge-check` |
| 1650 | filtro e cache no hook `conformidade` | custo de CPU, sem mudança de veredito declarada | nenhuma |
| 1652 | marca `sem-guarda` no `release.yml` | passo novo de publicação, sem leitor que libere | nenhuma |
| 1659 | cache de versão de outra versão do plugin avisa | silêncio vira aviso | nenhuma |
| 1661 | prova de sessão em curso, sem chamador | a trava de versão não muda | nenhuma |

A saída `rotulados` da catraca, que o `tech-lead` leva ao corpo do PR `homolog` para `main`, pede o token da API e não foi rodada aqui; a tabela vem de `gh pr list --label afrouxa-regra`.
