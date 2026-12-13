---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-teste-todo-modulo-prazo
commit: 40f42137378a9eab082ab3575849f84f5de0c8da
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049-teste-todo-modulo-prazo (E1.1804, PR 1438)

Diff `506a8c88..40f42137`, um commit: a carga dirigida sai do teste para `tests/apoio_carga_dirigida.py` (novo), `tests/test_ambiente_git.py` passa a usá-la e ganha dois testes (`ModoDirigido`), a spec de mutantes TM1-TM5 e o fragmento do changelog. Sem workflow, dependência, segredo nem código de produção. Primeira rodada: `forge-check parecer delta` sem parecer anterior; li o diff inteiro.

## Gatilhos
Gatilhos: teste de guarda da suíte do Forge (a conferência de que todo módulo de tests/ carrega sozinho), subprocesso do interpretador com código embutido.

## Leitura
- **Execução e entrada:** `tests/apoio_carga_dirigida.py:31` roda o interpretador por lista de argumentos (sem shell), com o código fixo da `:12-26`, nomes vindos do glob de `tests/*.py` ou de pacotes do próprio teste em pasta temporária; `PYTHONPATH` sai do ambiente (`:30`) e o prazo de 120 s fica. Não há entrada de fora do repositório: nenhum caminho de ataque.
- **Não confere menos (o pedido do brief):** o módulo que não carrega reprova (`tests/test_ambiente_git.py:443`, mutante TM1 morto); o que só carrega pelo caminho ou pelos módulos do anterior reprova (`:449`, com `ajuda` local e `this`, módulo do projeto com nome da biblioteca padrão; TM2-TM5 mortos). A biblioteca padrão é reconhecida pela origem real (`:20`: embutida, congelada ou sob a pasta `stdlib`/`platstdlib` resolvida), não pelo nome, então o arquivo de tests/ com nome da biblioteca é descartado (TM4 prova).
- **Sondas próprias** (pela `carregar_um_a_um` do head, pacote em pasta temporária): pacote de namespace posto no caminho pelo m1 e importado pelo m2 reprova (`No module named 'sub'`; a origem vazia vira a pasta corrente, fora da biblioteca, e é descartada); módulo falso sem `__spec__` posto em `sys.modules` pelo m1 reprova no m2. Na estação, `purelib` (`/usr/local/lib/python3.14/dist-packages`) fica fora de `stdlib` (`/usr/lib/python3.14`); onde o interpretador é compilado à mão os pacotes de terceiros ficam sob a pasta da biblioteca e não são descartados, o que não muda nada: eles carregam pelo caminho restaurado de qualquer jeito.
- **Resíduo (sem achado):** atributo que o m1 grava num módulo da biblioteca importado por ele (`json.MARCA = 1`) agora chega ao m2, que passa (rc 0); a carga antiga descartava o `json` e o m2 reprovava (`AttributeError`, rc 1, sondado). A mesma brecha já existia na carga antiga para o que estava carregado antes do laço (`os`, `sys`, `importlib`), o código de tests/ é do próprio repositório e passa por review, e o efeito é só um teste de carga mais largo nesse caso. Não há atacante nem ganho: não explorável, fica registrado aqui para quem quiser fechá-lo (por exemplo, comparar o `__dict__` dos módulos da biblioteca entre módulos) sem bloquear a troca de 120 s por 13 s.

Rodei `tests.test_ambiente_git.ModoDirigido` no head: 3 testes OK (12,4 s). Mutação oficial do Controlador (`/tmp/claude-0/forge-mutantes-v049-melhoria-v049-teste-todo-modulo-prazo-tech-lead.log`): TM1-TM5 mortos, rc 0. Pronto (`/tmp/claude-0/forge-pronto-v049-melhoria-v049-teste-todo-modulo-prazo-tech-lead.log`): 1450 testes afetados OK, rc 0.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do 40f42137 verde (suíte 1-10, bateria, catraca, instalação, teto de pulados, árvore provada; os pulados são os jobs de push na develop; falta só o que espera este parecer).
- ci: 40f42137378a9eab082ab3575849f84f5de0c8da verde

Ferramentas: leitura estática do diff, sondas em pacotes descartáveis e unittest local da classe. Sem varredura de segredo nem de dependência: o diff não traz segredo, dependência nem workflow.
