---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-init-instalar-pelo-lockfile
commit: cd66c31d3976cb19425281c22337f0dabe0089cf
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 2
bugs_baixos: 1
data: 2026-12-25
---
# QA: v052, comando de instalar pelo lockfile (PR 1785, E900.293)

Aprovado. O `forge-init` escolhe o comando certo em todos os casos testados. O efeito no projeto depende do patch de `docs/propostas/k152-pre-push.md`, que o modelo ainda não tem (A1). Afrouxamento real: não. Contra a develop `a26993d0d` mudam só o `bin/forge-init`, um teste (só linhas novas), a spec de mutantes e o fragmento do changelog; hooks, `templates/`, `stacks/` e controles não mudam.

- ci: cd66c31d3976cb19425281c22337f0dabe0089cf verde

Lido em `gh pr checks 1785`: as 10 partes da suíte, o teto de pulados, a instalação e a mutação da spec do pedido passaram; só a `bateria` que espera parecer seguia pendente.

## Achados

- A1 (recomendado) templates/projeto/.githooks/pre-push.local:8 · o modelo não tem a linha `instalar=`: o patch de docs/propostas/k152-pre-push.md não foi aplicado, e projeto novo não vê dica nenhuma. Anterior a este PR.
- A2 (recomendado) stacks/node-react/pronto.md:7 · projeto só com package-lock.json segue barrado: o pronto rápido chama pnpm, e o comando sugerido (npm ci) não o instala. Anterior; o corpo do PR declara.
- A3 (recomendado) bin/forge-init:73 · com o lockfile só em subpasta direta, a dica é a do pnpm, mas o `forge-copia --instalar` usaria npm ci nela. Igual à base; o corpo do PR declara.

## Critério → teste → resultado

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `package-lock.json` grava o npm | `test_com_package_lock_grava_o_npm` e sonda | um lockfile | passou; vermelho na base |
| `pnpm-lock.yaml`, os dois ou nenhum gravam o pnpm | `test_com_pnpm_lock_com_os_dois_e_sem_nenhum_grava_o_pnpm` e sonda | dois ao mesmo tempo; vazio | passou |
| Só arquivo na raiz do destino conta | `test_lockfile_da_pasta_corrente_nao_conta`, `test_pasta_com_nome_de_lockfile_e_lockfile_em_subpasta_nao_contam` | pasta corrente, pasta, subpasta | passou |
| Stack sem `por_lockfile` não muda | `test_stack_sem_por_lockfile_nao_muda` e sonda | chave ausente | passou |
| `instalar.json` sem `detecta` grava os comandos | `test_instalar_json_sem_detecta_grava_os_comandos` | chave ausente | passou |
| Aspa simples no comando fica vazio | `test_comando_com_aspa_simples_fica_vazio` | caractere especial | passou |

Acessibilidade e permissões: n/a (sem tela nem papel de usuário).

## Cenários e resultado real

Sonda em projetos descartáveis (caminho com espaço), `forge-init` da base e do head, modelo com o patch da proposta:

| Caso no destino | node-react, base | node-react, head | python, base e head |
|---|---|---|---|
| só `package-lock.json` | pnpm | npm ci | igual |
| só `pnpm-lock.yaml` | pnpm | pnpm | igual |
| os dois | pnpm | pnpm | igual |
| nenhum | pnpm | pnpm | igual |
| só `yarn.lock` | pnpm | pnpm | igual |
| lockfile só em subpasta | pnpm | pnpm | igual |
| `package-lock.json` como link para arquivo | pnpm | npm ci | igual |
| `package-lock.json` como link sem destino | pnpm | pnpm | igual |

- Com o modelo como está na branch e na develop, o `pre-push.local` gerado não tem linha `instalar=` (A1).
- Projeto só com npm, modelo com o patch e `pnpm` fora do PATH: rc 1, `falta no PATH: pnpm (...) Instale e envie de novo: npm ci --ignore-scripts` (A2).

## Mutantes

Cada condição mudada tem mutante: chave `por_lockfile`, ordem de `detecta`, raiz do destino, só arquivo, volta a `comandos` e `detecta` ausente (6 de 6, um por guarda). `bin/forge-mutante --cobertura --base a26993d0d7ce95355806e8f33081747d33277dbf`: as linhas 73 e 74 do `bin/forge-init` saem `coberta`, nenhuma sem mutante.

A rodada local não executou, nas duas tentativas: `forge-mutante: o semáforo da máquina saiu 3 e a máquina está acima do teto: CPU estrangulada no cgroup. Nada foi executado`. A prova é o check-run do mesmo sha, `mutação (specs do diff) (tests/mutantes/v052-init-instalar-pelo-lockfile.json)`: pass, 1m4s.

## Vermelho antes do verde

`bin/forge-testes --vermelho a26993d0d7ce95355806e8f33081747d33277dbf --modulos test_prepush_k152`:

```text
revertidos à base: bin/forge-init, changelog.d/v052-init-instalar-pelo-lockfile.md
mantidos no HEAD: tests/mutantes/v052-init-instalar-pelo-lockfile.json, tests/test_prepush_k152.py
tests.test_prepush_k152.ForgeInitEscolheOComandoPeloLockfile.test_com_package_lock_grava_o_npm · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=26; prova (asserção)=1
```

Os outros 26 passam na base e no head: guardam o que não pode mudar. Nenhum caiu no head.
