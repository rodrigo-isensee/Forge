---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-base-origin-proprio
commit: 4cf4be959ad578e00b93d8e748927f73d84efda0
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-26
---
# QA: v049-copia-base-origin-proprio

Escopo: v049 E1.3995, PR 1821 (corte K1 do cartão COPIA-LEVE-DISCO), diff de `001483881` a `4cf4be959`. A cópia de projeto com origin fora do GitHub passa a compartilhar o histórico do repositório principal: no brinquedo, o `.git` da cópia nova caiu de 172 MB para 1 MB.

- ci: 4cf4be959ad578e00b93d8e748927f73d84efda0 verde

## Achados
- A1 (recomendado) tests/test_forge_copia_base.py:34 · o módulo lê MOD.com_teto ao carregar (e a linha 110 o troca sem create=True): forge-testes --vermelho sai 2, sem veredito. O vermelho só saiu à mão. Usar getattr e create=True.
- A2 (recomendado) bin/forge-copia:2117 · base --desligar não avisa que há cópia dependente: cópia de ramo depois apagado no origin fica com fsck rc 26, mesmo recriada a base. Consequência escrita no PR; o modo local a leva a projeto fora do GitHub.

## Métrica no brinquedo
Servidor nu local com 121 commits de blobs aleatórios (`.git` do principal: 172 MB), origin fictício `https://git.exemplo.org/grupo/repo.git`, levado ao servidor por `insteadOf` só no clone, na busca e no envio. A base lê o `.git` do principal de verdade, sem `insteadOf`. git 2.53.0.

| Cópia nova (`du -sm <cópia>/.git`) | MB |
|---|---|
| antes: `forge-copia` da base `001483881` (base de objetos recusada, rc 2) | 172 |
| depois, sem base ainda (ausente: avisa e clona inteiro) | 172 |
| depois, com a base | 1 |

A cópia leve ficou com `count-objects` zerado e um alternates para a base. A base ocupa 172 MB uma vez só; criação em 5,0 s, atualização seguinte em 0,2 s.

Para rodar o brinquedo, `SANDBOX_RUNTIME` saiu do ambiente do processo de teste, com `HOME` e `XDG_STATE_HOME` no scratchpad, como a própria suíte faz. A base real da máquina não foi tocada.

## Critério, teste e resultado
| Critério (brief) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Métrica: cópia compartilha o histórico | brinquedo acima | histórico grande | passou |
| base ausente | clone antes do `--atualizar` | sem base | passou: avisa, clona inteiro, rc 0 |
| base sem `forge.conferida` | clone, depois `--atualizar` | marca ausente | passou: clona inteiro; a atualização confere e marca de novo |
| base que não é repositório, com a marca | clone e `--atualizar` | base inválida | passou: cópia inteira, `fsck` 0; `--atualizar` rc 2 sem tocar (pede `--desligar`) |
| base com alternates | clone | base que depende de outra | passou: clone não a usa |
| principal raso (um ramo e vários) | `base --atualizar` | nenhuma ref aceita | passou: rc 1, sem base e sem `.novo` |
| principal parcial (`blob:none`) | `base --atualizar` | objeto ausente no principal | passou fechado: rc 128 no git, sem base; a mensagem do git fala em corrupção do remoto |
| worktree do principal | `base --atualizar` | `.git` arquivo | passou: recusa, rc 2 (subpasta do principal funciona) |
| URL com usuário, host com maiúscula, um nome só, SSH, `~` | `base --atualizar` | lista positiva | passou: recusadas; o usuário sai mascarado; barra final aceita |
| origin do GitHub sem mudança | os comandos de rede da base antiga e da nova, na criação e na atualização, comparados | modo rede | passou: idênticos (2 de 2) |
| commit e envio da cópia leve | commit e `push`, `fsck` da cópia e do servidor | cópia que só empresta objetos | passou: mesmo sha no servidor, `fsck` 0 nos dois |
| íntegra depois de atualizar a base | ramo apagado e `develop` reescrita no servidor, `fetch --prune`, `--atualizar`, `gc --prune=now` numa cópia | ref podada na base | passou: `fsck` 0 em todas as cópias; o objeto sem ref segue na base |
| íntegra depois de `--desligar` e recriar | `fsck` das cópias | base recriada do principal | cópia da branch viva: `fsck` 0; cópia do ramo apagado: rc 26 (A2) |

Mudança de comportamento também no GitHub, declarada no PR: com o disco acima do limiar a base não nasce nem anda, e o git da base roda em sessão própria.

## Testes, vermelho e mutantes
- `python3 -m unittest tests.test_forge_copia_base tests.test_forge_copia`: `Ran 252 tests in 106.925s`, `OK`.
- `bin/forge-testes --vermelho 001483881105502a589496723c1070a5a1880660 --modulos test_forge_copia_base`:

```
vermelho: base=001483881105 head=55265404a1c7 módulos=test_forge_copia_base (restrito por --modulos)
test_forge_copia_base · sem veredito (prazo, sinal ou executor sem registro em B)
contagem: sem veredito=1
sem veredito: volta ao autor; não vale como vermelho nem como já falhava.
rc=2
```

- Vermelho à mão (não é a saída da ferramenta): árvore de `4cf4be959` em cópia no scratchpad, com `bin/forge-copia` da base e duas linhas do teste trocadas (`getattr` e `create=True`, ver A1): `Ran 82 tests`, `FAILED (failures=87, errors=6)`, contando subtestes. As falhas são de comportamento: URL própria não cria base, cópia repete o histórico, disco e credencial.
- `bin/forge-mutante --cobertura --base 001483881105502a589496723c1070a5a1880660`: rc 0; toda condição Python mudada sai `coberta`, nenhuma sem mutante.
- Mutantes: a rodada local não rodou (`forge-mutante: o semáforo da máquina saiu 3 e a máquina está acima do teto: CPU estrangulada no cgroup`, rc 2, duas tentativas). Vale a do CI no `commit:`: os 10 jobs `mutação (specs do diff)` verdes; nos logs deles, 77 linhas `morreu` para 77 mutantes declarados, nenhum sobrevivente nem sem veredito (10 das mortes por `(erro)` com o controle verde).

## Não medido em projeto real
- MB e tempo num projeto de verdade, com cerca de 1,3 GB de histórico; a primeira criação pode passar do teto de 120 s do atalho.
- Se o origin real cabe na lista: URL com usuário, host com maiúscula, um nome só ou SSH ficam sem base.
- Se o principal real é raso ou parcial (ficaria sem base) e se o `fsck --full` aceita o histórico antigo dele.
- O ganho medido em disco pela diferença do `df`; o `node_modules` não é deste corte.
- git de outra versão na máquina local (o CI roda a dele).

Acessibilidade: não se aplica (sem tela).
