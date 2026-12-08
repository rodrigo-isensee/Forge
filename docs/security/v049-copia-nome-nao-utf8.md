---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-nome-nao-utf8
commit: 4f8133582bcb1f8cb1da6bf52e098681cc1f2a73
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049 (PR 1321, nome não UTF-8 no limpar e no varrer, E1.972)

1ª rodada, head 4f813358 (cartão F2, COPIA-LIMPAR-NOME-NAO-UTF8). Li o diff inteiro contra a develop (d818a600): `bin/forge-copia` (3 pontos), a classe `NomeNaoUtf8` em `tests/test_forge_copia.py`, a spec nova `tests/mutantes/v049-copia-utf8.json`, a âncora realinhada em `tests/mutantes/v049-copia-limpar-clone-d2.json` e o fragmento do changelog. CI do head (run CI 48059011238 no sha 4f813358): 18 jobs verdes, suíte 1 a 10, instalação e bateria inclusas; a catraca refeita (48059108949) verde.

- ci: 4f8133582bcb1f8cb1da6bf52e098681cc1f2a73 verde

Testes do delta, um por vez (`FORGE_SUITE_PROCS=1`): os 7 de `NomeNaoUtf8` e `Limpar.test_o_que_nao_e_bytecode_ignorado_no_pycache_fica`, todos OK. Mutantes: `forge-mutante tests/mutantes/v049-copia-utf8.json` mata os três (guardas em `bin/forge-copia:303`, `:352` e `:810`); a guarda realinhada de `v049-copia-limpar-clone-d2.json` (`bin/forge-copia:352`) também morre.

## Gatilhos
Gatilhos: arquivo de controle que apaga cópias (`bin/forge-copia` limpar e varrer --apagar), entrada vinda do sistema de arquivos (nome de arquivo e de pasta)

## Achados

## Sondas

## Detalhe dos achados
**A limpeza nunca apaga cópia com arquivo estranho.** Antes do delta, o erro de decodificação derrubava o comando antes de apagar (falha fechada por acidente, com rastro na tela). Agora `bin/forge-copia:303` decodifica toda saída do `ler` com substituto, e conferi cada leitura que decide apagar: o status com o nome não UTF-8 não fica vazio, então segura (`:377`); o filtro do bytecode gerado (`:352`) recusa qualquer entrada com substituto (faixa `\udc80`-`\udcff`, a única que a decodificação com substituto produz, inclusive para os bytes de um substituto codificado), então o bytecode de nome não UTF-8 segura (ataque 3). Sondei o filtro direto: substituto na pasta (`!! \udcff/__pycache__/m...`) e substituto codificado no nome dão "não gerado"; só o legítimo passa. As demais leituras que agora deixam de cair também falham fechadas: chave de config não UTF-8 não casa a lista permitida (`:519`), branch local não UTF-8 difere da padrão (`:401`), stash e commits fora da origem seguram por não vazios; caminhos com substituto voltam aos mesmos bytes ao ir para o sistema de arquivos e para o argv, então a comparação com a raiz e o `rmtree` miram a pasta certa. Cópia limpa ainda sai (ataque 4), sem afrouxar o caminho legítimo.

**O nome cru não vai ao terminal.** `bin/forge-copia:810` põe a saída padrão em escape com barra invertida; a saída de erro já escapa por padrão. O varrer lista o nome por `repr` e o motivo com o caminho passa pelo escape (ataques 5 e 7, sem erro de codificação nem byte cru). O ponto vale só no ponto de entrada do script, que é como ele roda.

**Nada afrouxa.** O realinhamento da âncora da guarda d2 mantém a mesma guarda (o bytecode não ignorado segura) e ela continua morta; nenhum teste, invariante ou lista protegida foi removido.

Observado fora do delta, sem achado (proporcionalidade): nome de pasta em UTF-8 válido com caractere de controle sai sem escape no motivo e na linha de cópia apagada (`:448`, `:722`); quem o cria é o próprio agente na área de cópias, e o efeito seria só sequência de controle no terminal do dono. Vai como melhoria, não como achado deste PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, testes do delta e mutantes declarados na cópia própria, sondas locais da função de filtro, CI do head pela API. Faltam no PATH gitleaks, zizmor, semgrep e osv-scanner (lacuna); o delta não traz segredo, dependência nem workflow.
