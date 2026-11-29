---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-git-neutro
commit: 1ea120bab8596179c96c1c3241160dc8ebdf9aa6
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (melhoria/v048-git-neutro, PR 996, volta 1)

Gatilhos: hook fora do sandbox, execução de comando pela config de repositório do agente (SEG-GIT-FORA-DO-SANDBOX, G1), arquivo protegido (bin/forge-check).

Delta lido (`forge-check parecer delta`, 86cfe853..1ea120ba). No domínio: bin/forge-check (`GIT_NEUTRO`, `GIT_FILTRO`, `GIT_VALORES`, `GIT_SEM_TRANSPORTE`, `git_sem_filtros`, `git()`, bin/forge-check:598-645) e tests/test_fechar_corte.py:39-51, onde o git falso acha o subcomando depois das opções globais e não toca controle. Também lidos, embora fora do domínio: tests/test_git_neutro.py, tests/apoio_volta_unica.py:232-237 e os mutantes M13 a M18.

CI do head 1ea120ba (run 46247994387, headSha conferido): verde em todos os jobs, incluindo as cinco partes da suíte, a bateria (pareceres) e a catraca.

## Achados anteriores, estado no head
- A1 (bloqueante): corrigido. `merge[.].*[.]driver` entrou em `GIT_FILTRO` (bin/forge-check:607), e o driver vai para `FORGE_GIT_FALHA=false` (bin/forge-check:633, 609), o que fecha em falha porque o merge simulado conflita. A S1 foi refeita de ponta a ponta pelo hook parecer (`test_s1_driver_de_merge_nao_roda_no_hook_parecer`) e pelo `git()` direto, com `info/attributes` e com `.gitattributes`. Os três testes de A1 falham com o bin/forge-check de 86cfe853 e passam no head (rodei localmente, 14 OK no head; 7 falhas na base). Sondas minhas no `git()`, todas com o controle (git puro) rodando o driver: `include.path`, `includeIf.gitdir`, `config.worktree`, subseção com maiúsculas, subseção com `=` e `.`, `[MERGE "k"] DRIVER =`. Em todas, nenhuma marca e rc 1 (conflito).
- A2 (bloqueante): corrigido. `env_limpo` passa por `sem_manutencao` (tests/test_git_neutro.py:31), e a parte 3/5 do CI está verde.
- A3 (bloqueante): corrigido. A leitura passa a ser `--name-only` com duas trocas de `re`, sem laço por chave, e o custo fica em 6090571 (+0,341%). A parte 4/5 do CI está verde. A segunda troca só reescreve itens que começam por `--config-env=merge.`, então nenhum filtro recebe `false` e nenhum driver fica vazio.
- A4 (recomendado): corrigido. `-c log.showSignature=false` está em `GIT_NEUTRO` (bin/forge-check:606), provado por `test_programa_da_assinatura_nao_roda_no_log_nem_no_show` (`log` e `show`) e pelo M16.
- A5 (recomendado): corrigido. Fora de `GIT_REDE`, o ambiente leva `GIT_ALLOW_PROTOCOL=none` e `GIT_NO_LAZY_FETCH=1` (bin/forge-check:610, 641). A lista do ambiente vence a config da pasta. Sonda com `protocol.allow=always` e `protocol.file.allow=always` na pasta: `cat-file -e`, `show` e `rev-list --missing=error` de objeto ausente não rodaram o `uploadpack` (o controle rodou). M17 e M18 provam os dois lados, e o `ls-remote` segue com transporte.
- A6 (recomendado): segue como cartão, fora do delta. hooks/agentes.py:1124 e hooks/pesado.py:70 continuam com `Popen` fora do ponto único. Dono: o de hooks/agentes.py.

## Detalhe
Sem achado novo. O `ambiente` da chamada entra depois de `GIT_SEM_TRANSPORTE` e poderia reabrir o transporte, mas só o código do forge-check o passa (nunca a entrada do agente), então não há caminho de ataque. `GIT_VALORES` entra por último e nenhum chamador o sobrescreve.

## Riscos aceitos e ferramentas
Nenhum risco aceito. As sondas foram locais e passivas: repositórios descartáveis em TMPDIR, um script que só cria um arquivo-marca, nada de rede. Ferramentas da skill que faltam no PATH, registradas como lacuna: gitleaks, zizmor, actionlint, Semgrep CE e osv-scanner. O delta não toca workflow nem dependência.
