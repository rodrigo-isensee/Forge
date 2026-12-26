---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-brief-copia-instala-pelo-modelo
commit: 28dc05e2bc7698e1bacdb4b7b84b6abe11198295
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-12-26
---
# QA: v049, brief manda criar a cópia com --instalar (PR 1822, E1.4007, corte K5)

Aprovado. O brief gerado passa a trazer a opção nas duas formas da linha de cópia nova. Seguindo a linha num brinquedo, a cópia reaproveita as dependências quando há modelo conferido. Sem modelo, instala a própria. Hoje o produto não cria modelo sozinho (`bin/forge-copia:682`, cortes K3 e K4), então o reaproveitamento ainda não acontece no uso real, como o corpo do PR declara.

- ci: 28dc05e2bc7698e1bacdb4b7b84b6abe11198295 verde

Lido pela API de check-runs do commit: todos concluídos com sucesso ou pulados.

## Achados
- A1 (recomendado) bin/forge-check:12433 · A frase proíbe instalar à mão sem dar saída: lockfile fora da lista sai 0 sem instalar; 2.º lockfile do mesmo grupo é ignorado; falha sai 1, a cópia fica e repetir o comando sai 2.

## Métrica
Briefs gerados por `montar_brief` nas etapas de código, review, segurança e QA, contando as linhas com `criada com` sem `--instalar`.

| Árvore | Linhas de cópia nova | Sem a opção |
|---|---|---|
| base 001483881105 | 4 | 4 |
| head 28dc05e2bc76 | 4 | 0 |

As 4 saídas vêm das 2 formas de linha do código-fonte (código e parecer): de 2 sem a opção para 0.

## Critério → teste → resultado
O pedido não tem especificação nova, então os critérios são os do brief e do corte K5.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Linha da cópia de código traz a opção e a frase | CT-01: `test_a_copia_nova_do_codigo_traz_instalar_e_a_frase` | n/a | passou |
| Linha da cópia de parecer traz a opção e a frase | CT-02: `test_a_copia_nova_do_parecer_traz_instalar_e_a_frase` | review, segurança e QA | passou |
| Métrica: de 2 para 0 | CT-03: contagem acima | n/a | passou |
| Projeto com modelo pronto reaproveita | CT-04 e CT-05: brinquedo, autor e revisão | com e sem rede | passou |
| Projeto com lockfile e sem modelo | CT-06: brinquedo, autor e revisão | sem modelo | passou, instala a própria |
| Projeto sem dependências | CT-07: brinquedo, autor e revisão, e `test_instalar_so_avisa_que_nao_ha_o_que_instalar` | vazio | passou |
| Sem rede | CT-04, CT-08 e CT-09 | registro inalcançável | ver abaixo |
| Lockfile fora da lista ou em excesso | CT-10 e CT-11 | fora da lista | não instala (A1) |

## Cenários e resultado real
O comando foi o da linha do brief do head, com destino, branch e `--origem` do brinquedo, usando o `bin/forge-copia` do head. `HOME` e estado ficaram numa pasta descartável. "Sem rede" é o registro de pacotes apontado para uma porta fechada, com cache vazio.

| CT | Caso | Saída | O que se viu |
|---|---|---|---|
| 04 | modelo pronto, autor e revisão | 0 | `node_modules veio do modelo conferido`; o `filefrag` marca o arquivo de 3 MB como `shared` |
| 05 | modelo pronto, sem rede | 0 | veio do modelo, sem acessar o registro |
| 06 | lockfile sem modelo, autor e revisão | 0 | `sem modelo ... instalo a própria`, `npm ci --ignore-scripts`; o arquivo não é `shared` |
| 07 | sem dependências | 0 | `nenhuma stack detectada ... nada a instalar` |
| 08 | lockfile sem modelo, sem rede | 1 | `ECONNREFUSED`; a cópia fica na branch certa, sem dependências; repetir o mesmo comando sai 2 (destino ocupado) |
| 09 | `requirements.lock`, sem rede | 1 | `No matching distribution found`; fica a `.venv` incompleta |
| 10 | `yarn.lock` e `requirements.txt` | 0 | nada instalado |
| 11 | dois `package-lock.json` em subpastas | 0 | `ignorei web/package-lock.json`; só a primeira subpasta é instalada |
| 12 | `pnpm-lock.yaml` sem o `pnpm` na máquina | 1 | `comando de instalação indisponível` |

O modelo do CT-04 não nasce pelo produto. Ele foi semeado chamando o `forge-copia` com `ESPERA_AUTOMATICA` ligada só naquele processo, seguido de `deps --selar` real no brinquedo.

## A1: detalhe
- **Severidade:** média. **Dono:** `python-backend`, num cartão, junto do K3.
- **Passos:** criar a cópia pela linha do brief nos casos CT-08 a CT-12.
- **Esperado:** o brief diz o que fazer quando o `--instalar` não entrega as dependências.
- **Obtido:** a linha manda "nunca as instale nem as copie à mão" e não dá outro caminho.
- **Por que não bloqueia:** o corte K5 pede a proibição, e os casos não entram na métrica. A cópia e a branch ficam utilizáveis.
- **Sugestão:** completar a frase com "se o --instalar falhar ou não cobrir o projeto, relate". O A1 do review trata só da falha.

## Vermelho antes do verde
`bin/forge-testes --vermelho 001483881105502a589496723c1070a5a1880660 --modulos test_brief_copia_instala`, rc=0:

```
vermelho: base=001483881105 head=bd657481a9d0 módulos=test_brief_copia_instala (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v049-brief-copia-instala-pelo-modelo.md, docs/reviews/v049-brief-copia-instala-pelo-modelo.md, docs/security/v049-brief-copia-instala-pelo-modelo.md
mantidos no HEAD: tests/mutantes/v049-brief-copia-instala-pelo-modelo.json, tests/test_brief_copia_instala.py, tests/test_forge_copia.py
tests.test_brief_copia_instala.BriefMandaInstalar.test_a_copia_nova_do_codigo_traz_instalar_e_a_frase · H=ok · B=falha · prova (asserção)
tests.test_brief_copia_instala.BriefMandaInstalar.test_a_copia_nova_do_parecer_traz_instalar_e_a_frase · H=ok · B=falha · prova (asserção)
tests.test_brief_copia_instala.CopiaDoForgeComInstalar.test_instalar_so_avisa_que_nao_ha_o_que_instalar · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=1; prova (asserção)=2
```

O terceiro teste passa na base porque protege o comportamento do `forge-copia`, que este diff não muda.

Afetados no head `bd657481a`: o módulo novo, `BriefSugereACopia` e `BriefCitaACopiaJaCriada`, 30 testes, OK.

## Mutantes
Rodada do CI (job `mutação (specs do diff)` do commit revisado), com as guardas no lugar dos identificadores:

```
base=6e37dfceb95703944fc74aacca864e1398768298 rev=f11ac6a47b83307eebed7ed2bea0dcc497abdf99
morreu · bin/forge-check:12433 (a frase)
morreu · bin/forge-check:12552 (a opção na linha do parecer)
morreu · bin/forge-check:12552 (a frase na linha do parecer)
morreu · bin/forge-check:12556 (a opção na linha do código)
morreu · bin/forge-check:12556 (a frase na linha do código)
```

Os cinco cobrem cada trecho mudado em `bin/forge-check`. `bin/forge-mutante --cobertura --base 001483881105502a589496723c1070a5a1880660` não listou condição sem mutante. Não houve rodada local de mutantes, por causa da carga da máquina.

## Não verificado
- Instalação com registro real e rede de verdade.
- O grupo de dependências em `requirements.lock` com rede.
- Modelo criado pelo produto, que depende dos cortes K3 e K4.
- Acessibilidade e E2E: não há tela.
