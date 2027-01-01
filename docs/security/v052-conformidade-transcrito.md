---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-conformidade-transcrito
commit: 0197360ca74046926c7ff6e5340c7424236e034f
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-31
---
# Review de segurança: v052 E900.1540 (PR 2062, regras da pasta de configuração na pasta apontada)

Duas rodadas: a primeira, sobre `c6d22fe47`, reprovou por custo (A1); a segunda, sobre `0197360ca`, no fim do arquivo, aprova. O veredito que vale é o da segunda.

# Rodada 1 (head `c6d22fe47`, reprovado)

Gatilhos: controle do Forge (`hooks/conformidade.py`).

afrouxamento real: não. O diff só acrescenta alvos e recusas; a lista de escrita permitida (`formas`) não recebe a forma nova (`hooks/conformidade.py:2420`), e a palavra com a variável continua opaca para as outras regras (`:2766`).

A proteção está certa e só aperta. O que reprova é um check obrigatório vermelho por custo, com conserto pequeno (A1).

## Respostas
Comparei a base (`5f1056e9489417c8856247a799b06b75f5215c28`) com o head, entregando 32 entradas ao hook em pastas descartáveis, sem executar nenhuma.

1. **Algo recusado passou a ser aceito?** Não, em nenhuma das 32. `forge-check comparar`: 239 casos, nenhum aceite novo.
2. **As regras valem na pasta apontada?** Sim, por ferramenta de edição e por terminal: caminho literal, variável na linha, comando aninhado, edição no lugar, mover para dentro e git. A base aceitava e o head recusa.
3. **A pasta de sempre segue protegida?** Sim, com qualquer valor da variável, também na linha que a troca.
4. **O uso legítimo segue livre?** Sim, no que testei: ler a configuração, gravar arquivo vizinho e gravar arquivo de mesmo nome fora da pasta.

## Achados da rodada 1 (fechados na rodada 2)
- A1 (bloqueante) hooks/conformidade.py:5796 · o corpus dos hooks passa do teto de custo no CI (7221070 passos) e o check `bateria` reprova; leia a pasta apontada uma vez e, sem ela, não acrescente passo por regra (também em :3017, :2762 e :2420)

## Sondas da rodada 1
- S1 · test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks no CI do head · espera: nenhum excesso de custo · obtido: 7221070 passos, acima do teto

## Detalhe dos achados da rodada 1
**A1.** Evidência: parte 5/10 da suíte, job 164272470603, `tests/test_hooks_volta_corpus.py:228`. O teste conta passos, não tempo: não é prazo nem carga da máquina, e relançar não resolve. Medido aqui com o mesmo contador, noutra versão da stack (a do CI não estava à mão): base 7150009, head 7258849, ou seja, 108840 passos a mais, com os subprocessos iguais. O corpus roda sem a variável, então o custo recai sobre quem não a usa.

Severidade: baixa como segurança (nenhum caminho de ataque); bloqueia por ser defeito provado em check obrigatório. Correção mínima, em quatro pontos: em `termos_da_politica`, chamar `pastas_da_config()` uma vez, fora do laço, e só chamar `na_config` se houver pasta; em `checar_texto`, `alvos_da_escrita` e `caminho_barrado`, só montar a parte nova com `self.config` preenchido. Ensaiei isso numa cópia descartável: 7152399 passos, 2390 acima da base, e os 14 testes do item passam. O número na versão do CI só o CI confirma. Não suba o teto. Esforço: P. Dono: `tech-lead`.

## Riscos aceitos e ferramentas da rodada 1
Nenhum risco aceito. Rodados aqui: os 14 testes de `tests/test_conformidade_transcrito.py`, OK; a comparação das 32 entradas; `forge-check comparar`; a medida de custo. O log completo do job não foi lido (destino de rede não liberado): usei o resumo e as anotações dele. Mutação das duas specs do diff: verde no CI do head. Varredura de segredo e de dependência à parte: não rodei; o diff não traz dependência.

CI do head: concluído, vermelho na parte 5/10 da suíte e, por ela, na `bateria`; as outras nove partes, verdes.

# Rodada 2 (head `0197360ca`, aprovado)

- ci: 0197360ca74046926c7ff6e5340c7424236e034f verde

Delta lido: `c6d22fe47..0197360ca`, um commit (`hooks/conformidade.py`, `docs/hooks.md`, o teste do item, as duas specs de mutação e o fragmento do changelog).

afrouxamento real: não. O delta só acrescenta recusas quando há pasta apontada; sem ela, pula trechos que não produziam nada.

## Achados

## Sondas

## Detalhe dos achados
**A1 fechado.** A pasta apontada é lida uma vez, fora do laço (`hooks/conformidade.py:5800`), e os outros três pontos só montam a parte nova com pasta apontada (`:2424`, `:2767`, `:3025`), assim como o do link (`:2839`). A parte 5/10 da suíte, que reprovava, passou no CI deste head. Medido aqui com o mesmo contador, na mesma versão da stack da rodada 1: base 7150009, head 7152273, 2264 passos a mais, com os subprocessos iguais e nenhum excesso. O teste em `tests/test_conformidade_transcrito.py:109` segura isso.

**A leitura única perde alguma troca da variável?** Não. O hook é um processo por decisão, e o comando avaliado ainda não rodou: ele não muda o ambiente do hook. A troca escrita na linha é lida do texto do comando, em `pela_config`, e essa parte não mudou. Nas sondas de troca (no meio da linha, em prefixo, repetida, por `export` e por `unset`), nenhuma recusa anterior virou aceite.

**Regra nova do arquivo de configuração de dentro da pasta apontada.** Só aperta. Recusa por ferramenta de edição, por link, por redireção, cópia, mudança de nome, remoção, comando aninhado e texto de programa. O arquivo do home segue protegido com qualquer valor testado. Seguem livres a leitura, o arquivo de mesmo nome numa subpasta ou no projeto e a pasta que a variável não aponta. A forma trocada em `:2425` não tira proteção: nenhuma regra da política cita o caminho que ela substitui.

**Limite declarado.** O de `docs/hooks.md:57`, sobre o `cd`, já existia na base e na rodada 1; o delta só o documenta.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodados aqui: 55 entradas entregues ao hook na base, em `c6d22fe47` e no head, sem executar nenhuma, com home e pasta de configuração descartáveis (nenhum aceite novo; 22 recusas novas sobre `c6d22fe47`); os 17 testes de `tests/test_conformidade_transcrito.py`, OK; `forge-check comparar` da base ao head, 239 casos, nenhum aceite novo; a medida de custo na base e no head. Mutação das duas specs do diff: verde no CI do head. Varredura de segredo e de dependência à parte: não rodei; o delta não traz dependência.

CI do head: as dez partes da suíte verdes; pendentes só os status que esperam o parecer e o rótulo.
