---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-erros-p4
commit: 2bc083606baa7fb01c1253262496b9418d9be324
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (PR 1100, P4 do aprendizado com os erros, E14.1058), 1ª rodada

Escopo: só o diff `df18e74d..2bc08360` (`scripts/promover-homolog.py`, `tests/test_promover_homolog.py`, `tests/test_reval_delta.py`, `tests/test_qa_lote_l08.py`, `tests/mutantes/v048-erros-p4.json`, `changelog.d/v048-erros-p4.md`).
- ci: 2bc083606baa7fb01c1253262496b9418d9be324 verde

CI: `gh pr checks 1100` / `gh run view 46658929767` (headSha 2bc08360, completed success): suíte 1/10 a 10/10, baterias, instalação e catraca em pass; os jobs de push na develop em skipping. Rodado aqui: `python3 -m unittest tests.test_promover_homolog` (54 OK) e as sondas abaixo.

Gatilhos: controles-do-forge (portão novo na promoção develop -> homolog, `docs/regras/R-SEGURANCA.md`), entrada-nao-confiavel (retro e pedidos da pasta de controle)

## Pontos pedidos

1. Promover sem a retro: não passa. O portão está nos dois caminhos de versão nova, o passo 3 (`scripts/promover-homolog.py:292`) e o `--conferir-ref` (`:211`), antes do `conferir_contra_main`; sem versão nova não roda, como no desenho. Sondas locais (HOME temporário, `conferir_retro_de_erros("9.9.9")`): sem retro, PARA 1; retro sem o erro da janela, PARA 1; retro por link simbólico, PARA 1 (o `ler` do `bin/forge_erros.py` abre com `O_NOFOLLOW`); módulo ausente, PARA 1 com `FileNotFoundError`. Provas no teste: `test_sem_retro_a_release_para_antes_do_pr`, `test_erro_da_janela_fora_da_retro_para`, `test_modulo_ausente_ou_que_cai_para`.
2. Retro forjada: passa, e isso não é porta deste diff. A retro mora na pasta de controle, que todo agente da estação escreve, e a autoria (`Autor: forge:agile-coach`) é declarada, não provada: é a D1 em aberto do desenho, já registrada no parecer do P1 (`docs/security/v048-forge-erros.md`). Sonda local: sem retro anterior, uma 1ª retro com `Janela:` que começa depois do erro anotado passou (`retro dos erros: 9.9.9 com todo erro da janela classificado`), porque o início da 1ª janela é o declarado (`bin/forge_erros.py:104`). Fora do delta, vai como cartão (abaixo). O caminho realista é um agente da própria fábrica escrevendo o artefato de processo; o portão evita o esquecimento, não a fraude, e a main segue só pelo merge do usuário (`docs/regras/R-MAIN.md`). Baixa.
3. Carregamento do módulo: seguro. `FORGE_ERROS` (`:51`) sai do `__file__` do próprio script, a mesma confiança do `FORGE_CHECK` e do `FORGE_FECHAR`; não vem da ref promovida, de variável de ambiente nem do HOME. O `try` (`:190-196`) pega toda `Exception` (spec nulo, arquivo ausente, erro na carga ou na leitura) e para: falha fechada. `parar` sai por `SystemExit`, fora do `except`.
4. Leitura do caminho: segura. A raiz é `Path.home() / ".forge-contrib"` (`:189`), pasta de controle fora do repositório (outro repositório git), então um commit de texto na branch não muda o que o portão lê. A versão passa pela forma `<n>.<n>.<n>` antes de virar nome de arquivo; a leitura é só arquivo regular, sem link e com teto de tamanho; os motivos impressos (`:197-199`) trazem chaves já limpas pelo `FORA_DO_NOME` e no máximo 20 linhas.
5. Citação na guarda C-2 (`tests/test_reval_delta.py:148`, `(1, "nome")`): aceitável. A única ocorrência de `docs/retrospectivas/` no script é a docstring (`:14`), nome do arquivo e não leitura do `docs/retrospectivas/` do repositório; a leitura real fica no `bin/forge_erros.py`, já conhecido na lista (`:144`). Uma mudança só de texto em `docs/retrospectivas/` do repositório não altera a promoção, então não abre o atalho da volta só de texto que a C-2 guarda.

## Plano em cartões
- Cartão (fora do delta, para o dono do `bin/forge_erros.py`, junto da D1): a 1ª retro de erros, sem anterior, escolhe o próprio início da janela (`bin/forge_erros.py:104`); ancorar esse início num marco que a retro não escreve (a data da tag ou da release anterior) ou exigir a 1ª retro pelo aceite do usuário. Esforço P.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. D1 (autoria declarada da retro) segue como decisão em aberto do desenho.
Ferramentas: varredura de segredos e SAST não estão no PATH desta estação (lacuna registrada). O diff não tem credencial nem configuração.
