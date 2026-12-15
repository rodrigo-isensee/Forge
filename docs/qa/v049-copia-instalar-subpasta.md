---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-instalar-subpasta
commit: 8f230903d661a8246ebb487a361acdc45c42238b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049 (E1.2369, PR 1531, corte C5 do COPIA-LEVE-DISCO)

Aprovado sobre o `commit:` acima. O head do PR (`a24cf832`) só soma o parecer do review em `docs/reviews/`. Os achados de documentação do review (`pronto.md` do node-react e a ADR 0001) são do domínio dele; não os reabro nem os conto aqui.

- ci: 8f230903d661a8246ebb487a361acdc45c42238b verde

O run do `Revisar-sha` terminou verde (suíte 1 a 10, mutação das cinco specs, instalação 3.14, teto de pulados). O do head `a24cf832` está verde fora de `bateria (pareceres)`, `bateria` e `catraca`, que esperam os pareceres. O diff entre os dois é só o arquivo do review.

## Critério → teste → resultado
O pedido não tem `CA-n` de UX; as obrigações são os três ataques da linha C5 do desenho (`docs/arquitetura/copia-leve-disco.md`) e o comportamento descrito no corte.

| Obrigação | Teste (`tests/test_forge_copia.py`) | Fronteira protegida | Resultado |
|---|---|---|---|
| lockfile numa subpasta direta instala nela | `Subpasta.test_lockfile_em_subpasta_instala_nela` | profundidade 1, `cwd` da subpasta | passou; vermelho na base |
| ataque: subpasta que é link para fora | `Subpasta.test_subpasta_que_e_link_para_fora_nao_instala` | `realpath` igual ao literal; nada gravado fora | passou; só a mutação prova (ver abaixo) |
| ataque: subpasta que é link para mais fundo | `Subpasta.test_subpasta_link_para_mais_fundo_nao_instala` | profundidade 1 | passou; só a mutação prova |
| ataque: lockfile que é link (raiz e subpasta) | `Subpasta.test_lockfile_que_e_link_nao_conta` | lockfile-link não conta | passou; vermelho na base |
| ataque: dois lockfiles, ordem fixa | `test_raiz_vem_antes_da_subpasta_e_avisa_a_ignorada`, `test_duas_subpastas_instala_so_na_primeira_em_ordem_alfabetica`, `test_comandos_por_lockfile_e_ordem_de_detecta` | raiz antes, alfabética, ordem de `detecta`, só o primeiro, o resto avisado | passou; vermelho na base |
| ataque: nome de pasta com shell | `Subpasta.test_nome_de_pasta_com_shell_nao_executa` | argv sem shell; nada criado na cópia nem na origem | passou; vermelho na base |
| comando próprio por lockfile | `Subpasta.test_comando_do_lockfile_proprio` | `por_lockfile` troca `comandos` | passou; vermelho na base |
| spec inválida sai 1 (barra em `detecta`, `por_lockfile` fora de dicionário ou de argv, `comandos` não lista) | `Subpasta.test_spec_invalida_do_c5_sai_1`, `Instalar.test_spec_invalida_sai_1` | entrada de spec | passou; vermelho na base |
| node-react detecta `package-lock.json` depois do pnpm e instala com `npm ci` | `Subpasta.test_node_react_instala_o_package_lock_com_npm_ci`, `Instalar.test_todo_instalar_json_usa_modo_congelado_ou_hash_e_detecta_o_lockfile` | ordem fixa; modo congelado | passou; vermelho na base |
| sem lockfile, "nenhuma stack detectada" e rc 0 | `Instalar.test_stack_nao_detectada_avisa_e_sai_0` | vazio | passou |

## Vermelho antes do verde
Comando: `bin/forge-testes --vermelho 239434065fc960ac1ddbd49455b6d74037bbe658 --modulos test_forge_copia` (rc=0).

```
vermelho: base=239434065fc9 head=a24cf8324d16 módulos=test_forge_copia (restrito por --modulos)
contagem: não prova (passa na base)=160; prova (asserção)=6; prova (exceção)=3
```
Provam: os testes de lockfile em subpasta, lockfile-link, duas subpastas, raiz antes da subpasta, shell no nome, comando próprio, ordem de `detecta`, spec inválida e a spec do node-react. Dois testes passam na base e não provam sozinhos: os de subpasta-link para fora e para mais fundo. Na base não existe busca em subpasta, então "não instala" já era verdade. Quem os prova é a mutação que tira a exigência de caminho real igual ao literal (`bin/forge-copia:303`), que os derruba. Aceito, porque os dois guardam um ataque que só existe com o código novo.

## Mutação
`bin/forge-mutante` das três specs `tests/mutantes/v049-copia-instalar-subpasta.json`, `-2.json` e `-3.json`, rc=0, `rev=a24cf8324d16`. Todos os 17 mutantes morreram:
```
bin/forge-copia:302 e :303 (link, raiz antes, ordem alfabética) · :304 (aviso dos outros) · :306 (primeiro achado, vazio) · :311 (lista de argv)
:325 (por_lockfile dicionário e argv) · :326 (barra em detecta) · :329 (spec inválida sai 1) · :336 (comando por lockfile) · :339 (cwd da pasta)
stacks/node-react/instalar.json:1 (ordem de detecta e npm ci)
```
As specs antigas (`v0476-stack-deps.json` e `-2.json`) foram realinhadas ao novo texto e passaram no CI. `bin/forge-mutante --cobertura --base 239434065fc960ac1ddbd49455b6d74037bbe658` lista todas as condições do diff como cobertas por mutante declarado (rc=0), sem linha de guarda descoberta. Dois mutantes dão "erro do teste sob o mutante com o controle verde", o que vale como morte.

## Sonda própria
`achar_lockfile` sobre uma cópia com `pnpm-lock.yaml` na raiz e `package-lock.json` em `web/`: devolve o pnpm da raiz e avisa `ignorei web/package-lock.json`. Pasta oculta vazia na raiz não atrapalha.

## Janela de carga
Início da rodada: `nr_throttled 386603` de `nr_periods 1059197` no `cpu.stat` do cgroup (sem `cpu.pressure` legível). A rodada é de correção, sem medida de velocidade nem E2E; a carga não entra no veredito. O `forge-mutante` apontou folga da máquina (load1/nproc 0.00) e rodou sem a vez da trava.

## Parecer
Aprovado. Não encontrei defeito. Os três ataques do C5 estão barrados e provados por teste de comportamento, o vermelho antes do verde foi visto, todos os mutantes morreram e o CI do head está verde. Sem achado de QA e sem bug em `docs/qa/bugs/`.
