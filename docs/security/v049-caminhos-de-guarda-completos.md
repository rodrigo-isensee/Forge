---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-caminhos-de-guarda-completos
commit: 33f23a1142afbd3fe9a779eadecd769f90873636
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: v049 (E1.3571), caminhos de guarda completos (PR 1694)

Escopo lido: o diff de 0e4dbca8 a 33f23a11 (`bin/forge-changelog`, ADR 0021 item 3, `tests/test_changelog_guarda.py`, duas specs de mutante e o fragmento), mais quem usa a lista: `release --sem-guarda`, `--anexar`, `conferir` e o job `release` de `.github/workflows/release.yml:196`. Modelo de ameaças: `docs/security/ameacas/v049-versao-patch-v2.md` (V1.1a e V1.1h).

Gatilhos: controles do Forge (a lista que decide a marca "sem guarda", lida pelo job de release do CI)

**Afrouxamento real: não.** A lista só cresce (6 entradas novas, nenhuma retirada). O `\n` somado ao caminho não muda o casamento das entradas antigas, que são prefixos sem `\n`. A troca na spec `v049-versao-escritor-unico-3.json` só acompanha a linha mudada.

- ci: 33f23a1142afbd3fe9a779eadecd769f90873636 verde

## Achados
- A1 (recomendado) bin/forge-changelog:229 · não explorável: já existia. Submódulo novo sob caminho de guarda, com `ignore = all` no `.gitmodules`, some do diff: reproduzido, `sem-guarda-cabe` dá rc 0. O repo não tem submódulo, e quem o poria já cria a marca à mão (V1.1h). Conserto: `--ignore-submodules=none`
- A2 (recomendado) bin/forge-changelog:41 · não explorável: já existia. Hook declarado dentro de `.claude-plugin/plugin.json` ficaria fora da lista (a pasta não pode entrar: toda release muda a versão). Hoje o manifesto não declara hook nem servidor. Conserto: comparar o manifesto sem o campo `version`

## Sondas

## Detalhe dos achados
Pergunta do brief: uma release que toca guarda ainda ganha a marca por rename, por apagar ou por modo do arquivo? **Não.** Sonda num repositório descartável, com um só commit entre as duas pontas; `sem-guarda-cabe` deu rc 1 e listou os seis caminhos:

| Mudança | Caminho | Listado |
|---|---|---|
| apagar | `scripts/apagar` | sim |
| só o modo (644 para 755) | `migrations/modo` | sim |
| rename para fora | `stacks/renomear` | sim |
| rename para dentro | `bin/entrou` | sim |
| arquivo vira link simbólico | `.githooks/link` | sim |
| arquivo vira link simbólico | `tests/catraca.py` | sim |

O rename conta pelos dois lados por causa do `--no-renames` (`bin/forge-changelog:229`); `test_rename_para_fora_conta` prova o lado de fora nos seis caminhos novos. A árvore não tem link simbólico nem submódulo, então nenhum arquivo de guarda aponta hoje para conteúdo fora da lista.

**A1** · severidade baixa · esforço P · dono: tech-lead. Outro caminho achado, diferente dos três perguntados. Entrada: `hooks/sub` como submódulo novo e `.gitmodules` com `ignore = all`; esperado rc 1, obtido rc 0, sem listar nada. Não bloqueia: não é regressão deste diff, pede um PR com submódulo aprovado e mesclado, e não dá a quem tem escrita nada além do que a V1.1h já registra. Cabe no mesmo cartão do nome com acento, que mexe na mesma linha.

**A2** · severidade baixa · esforço P · dono: tech-lead. Achado por leitura, sem sonda. Vale se um dia o manifesto passar a declarar hook ou servidor; hoje os hooks moram em `hooks/hooks.json`, que está na lista.

Os caminhos que o review lista no A1 dele (`tests/neutralidade.py`, o CI e o devcontainer do modelo de projeto, entre outros) não abrem ataque: a neutralidade é lida da árvore a cada envio (`.githooks/pre-push:357`), e não fica carregada na sessão. Concordo com o cartão à parte. O nome com acento já está nas ideias e não foi contado aqui.

Teste de abuso no head: `tests/test_changelog_guarda.py`, 35 testes OK. Suíte (10 partes), mutação das duas specs, instalação e catraca: verdes no CI do head; só `bateria (espera parecer)` estava pendente, à espera deste parecer.

## Riscos aceitos e ferramentas
Nenhum risco aceito novo. Varredura de segredos local não rodou (ferramenta ausente no PATH); o diff não traz credencial nem configuração.
