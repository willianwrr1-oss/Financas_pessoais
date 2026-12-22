# Next Finanças (antes Finanças Pessoais): documentação do projeto (registro para atualizações futuras)

Registrado em 05/11/2026 a partir do pacote de migração; atualizado em 21/12/2026 com a função Update, a revisão de segundo plano (seção 12) e o layout de tablet (seção 13). O texto abaixo é o `HANDOFF.md` original com as seções 1, 2, 6 e 8 ajustadas e a seção 12 acrescentada.

## 0. Resumo rápido

- **App:** Finanças Pessoais (identificador técnico `meubolso`, appId `com.willian.meubolso`), um único `index.html` com JavaScript puro, dados no IndexedDB, três idiomas (pt, en, es), empacotado como APK com Capacitor 8.5.2. Versão atual: **3.1** (22/12/2026), com armazenamento online no Google Drive (seção 16), novo nome Next Finanças, novo ícone e abertura animada (seção 15), cor das barras do sistema (seção 14.1), layout para tablet (seção 13) e função Update em segundo plano.
- **Repositório:** `willianwrr1-oss/Financas_pessoais` (antes `meubolso-app`), **público**. Branch `main`. Workflow "Gerar APK" (`.github/workflows/apk.yml`).
- **Arquivos do projeto:** `index.html`, `patch_android.py`, `package.json`, `package-lock.json`, `capacitor.config.json`, `icon-512.png`, `icon-foreground.png`, `.github/workflows/apk.yml`, e `pwa-referencia/` (só consulta).
- **Onde o código vive agora:** não está neste Projeto, só a documentação. Para trabalhar, anexar o `index.html` atual (e `patch_android.py`/`apk.yml` se mexer no Android) numa conversa nova, junto com este documento.
- **Pendências abertas (aguardam confirmação do Willian antes de aplicar):** seção 10, itens 1 e 2. O item 3 (paciência/copas) é outro assunto.
- **Regra de ouro:** não perder nem recriar a pasta `signing/` sem plano (seções 6 e 12). Ela está num repositório público, ver o risco na seção 12.

### Prompt de retomada (colar na conversa nova, com este documento e o `index.html` atual anexados)

> Estou continuando o projeto "Finanças Pessoais" (app Android em um único index.html, Capacitor, build pelo GitHub Actions no repositório willianwrr1-oss/Financas_pessoais). Leia a documentação inteira antes de qualquer coisa e trabalhe direto no index.html anexado. Responda em português do Brasil, de forma direta. Entregue só os arquivos alterados e diga em que pasta do repositório subir (uso o app do GitHub no celular). Não gere arquivos de PWA. A cada versão nova, acrescente um item no início de APP_HISTORY. Pergunte antes de aplicar as pendências da seção 10.

---

# Finanças Pessoais – documentação de transferência

Projeto de Willian (Analista de Qualidade Sênior, pt-BR). Aplicativo de finanças pessoais com visual inspirado no Nubank (roxo), 100% local, sem servidor. Este documento permite continuar o trabalho em outra conta do Claude sem nenhum histórico de conversa.

## 1. Situação atual

- Nome atual: **Finanças Pessoais** (antes "Meu Bolso"; o identificador técnico continua `meubolso`).
- Distribuição: **somente APK Android** por enquanto. Existe também uma versão PWA, mas toda atualização nova é entregue apenas para o APK. Não gere arquivos de PWA a menos que ele peça.
- O celular dele é Android 16.
- O APK é compilado no GitHub Actions. **Desde 20/12/2026 o repositório se chama `Financas_pessoais` (github.com/willianwrr1-oss/Financas_pessoais, antes `meubolso-app`) e está PÚBLICO**, para que a função Update do app leia as Releases sem login (ver seção 12). Não há como compilar Android no ambiente do Claude (sem Android SDK); o primeiro build real acontece no GitHub.
- Idiomas do app: Português (padrão), Inglês e Espanhol.

## 2. Como Willian gosta de trabalhar

- Responde em português do Brasil, tom direto. Prefere texto natural, sem estrutura mecânica nem conectores de enfeite.
- Usa o **aplicativo do GitHub no celular** para subir arquivos (Add file → Upload files). Explique passos pensando nisso.
- Entrega esperada a cada atualização: o `index.html` novo e, só quando mudarem, `capacitor.config.json` e/ou `patch_android.py`. Ele sobe no repositório `Financas_pessoais` e roda a Action.
- Pede "só informação" ou "é só pergunta" às vezes: nesse caso não execute nada.

## 3. Arquitetura

### 3.1 O app
Um único `index.html` (~189 KB) com JavaScript puro, HTML e CSS. Sem frameworks e sem bibliotecas externas. Gráficos (rosca, cascata, linha, colunas, velocímetro) são desenhados à mão em SVG. O PDF do relatório é montado à mão: canvas → JPEG → arquivo PDF A4 com 4 ou mais páginas.

**Importante:** o código-fonte original era modular (arquivos `a00_i18n_data`, `a0_i18n`, `a_core`, `b_charts`, `c_views`, `d_views2`, `e_actions` + `style.css`, juntados por um `build.py`). Essa pasta de trabalho se perdeu com o ambiente anterior. O que existe hoje é o `index.html` já montado, e é nele que se deve trabalhar. Se quiser, o novo Claude pode separar de novo em módulos, mas não é necessário.

Marcador de data: o rodapé mostra "Data da última versão atualizada". Antes era o texto `__BUILD_DATE__` substituído no build; agora, ao editar o `index.html` direto, atualize a data manualmente (procure o rodapé perto de `Desenvolvido por:`, linha ~3330).

### 3.2 Mapa de funções (no `index.html`)
- **Núcleo:** `DB` (IndexedDB), `D` (estado em memória: `tx`, `fixed`, `cfg`), `CFG0()` (configuração padrão), `persist()`, `stats()`, `carry()`, `cardAfter`, `catTotals`, `spendOf`, `incomeOf`, `billsFor`/`activeIn`, `payKey`/`isPaid`, `alertAt`, `goalFor`/`setGoal`/`monthDeposits`, `interestOf`, `THEMES`/`applyTheme`, `CATS`/`CATBY`/`rebuildCats`/`catNameIn`, `PL()` (acesso a plugins do Capacitor).
- **Gráficos:** `donutSvg`, `waterfallSvg`, `lineSvg`, `colSvg`, `gaugeSvg`, `insights`, `savYear`, `simulate`.
- **Telas:** `vHome`, `vSav` (poupança), `vFix` (contas fixas), `vInd` (indicadores), `vOpt` (opções), `render`; sobreposições com `ovOpen`/`ovSet`/`closeTop`; `dlg`, `toast`; formulário `openForm`/`saveForm`/`askDelete`; gerenciador de categorias `catmgrHtml`/`catEditHtml`.
- **Ações:** objeto `ACT` com os cliques; backup (`saveSnap`, `writeFolder`, `externalBackup`, `autoBackupTick`); notificações (`syncNative`, `askNotif`, `notify`, `checkAlerts`, `scheduleTriggers`); `icsText` (calendário); `makePDF`/`buildPDF`; `saveFile`; inicialização no fim do arquivo.
- **Idioma:** `tr('texto em pt {0}', args)`; dicionário `I18N_ROWS` (cerca de 473 linhas `[pt, en, es]`, começa por volta da linha 215); `setLang`; nomes de mês por idioma; formatos `Intl` por idioma (espanhol usa `useGrouping:'always'` e `currencyDisplay:'narrowSymbol'`); nomes de categoria por idioma em `CATNAME` e `cfg.names`; biblioteca `EMOJIS` com 87 emojis.

Para achar qualquer coisa, use `grep -n` no `index.html`.

## 4. Modelo de dados

Banco: IndexedDB `meubolso`, versão 1, object store `kv`, chaves `tx`, `fixed`, `cfg`, `snaps`, `dirHandle`. Valores monetários são **inteiros em centavos**. Datas são `AAAA-MM-DD`; meses (`ym`) são `AAAA-MM`.

**Lançamento (`tx`):**
- Comum: `{id, kind:'receita'|'conta', cat, v, desc, date}`.
- Poupança: `{id, kind:'poup', sav:true, mov:'credito'|'debito', bank, v, desc, date}`. Crédito = depósito, débito = resgate.
- Cartão: `{..., card:true, pd, grp, n, N}`; compra parcelada gera N lançamentos (parcela `n` de `N`), mesma `grp`. `pd` é a data da compra; `date` é o vencimento de cada parcela.
- Conta fixa paga: `{..., src:'fx:<idDaConta>:<ym>'}`.

**Conta fixa (`fixed`):** `{id, desc, v, day, cat, start, months}`. `months` 0 = sem fim; 1 = só uma vez; N = N meses contando o de início.

**Configuração (`cfg`):** `goal`, `yield` (0,5 %/mês), `backup {every, dest:'internal'|…, lastSnap, lastExt, pending}`, `notified`, `cats` (categorias criadas), `removed`, `names` (nomes por idioma), `emojis`, `theme` (roxo/azul/verde/cinza), `interest` (juros por ano: `{"2026": centavos}`), `goals` (meta mensal de depósito: `{"2026-01": centavos, ...}`). O idioma fica no `localStorage` (não em `cfg`; isso já causou um bug).

**Backup exportado (.json):** `{app:'meubolso', version:1, exportedAt, tx, fixed, cfg:{goal, yield, theme, cats, removed, names, emojis, lang, interest, goals}}`. A importação valida `app==='meubolso'`. Restaurar o backup do PWA dentro do APK recupera todos os dados.

## 5. Regras de negócio (decididas por ele)

- **Saldo do mês** = sobra acumulada dos meses anteriores (`carry`) + receitas − despesas − depósitos na poupança (+ resgates).
- **Compras no cartão não entram em saldo, despesas nem indicadores.** Aparecem só na tela do cartão; na tela inicial só a soma da fatura. O pagamento da fatura é um lançamento comum de despesa na categoria `fatura`, que o próprio Willian lança. A tela do cartão abre no mês atual e tem um gráfico de linha anual.
- **Meta de depósito mensal:** vale do mês em que foi definida em diante; alterar num mês muda esse mês e os seguintes, os anteriores ficam como estavam. O velocímetro (0–100 %) trava o ponteiro em 100 %, mas o texto mostra o valor real acima disso. Título do quadro: "Atendimento à meta de depósito mensal".
- **Poupança:** tabela com bancos nas linhas e meses nas colunas; campo "Juros" por ano; rendimento estimado 0,5 % ao mês.
- **Contas fixas:** recorrentes por dia do mês; marcar como paga cria um lançamento. As contas fixas pagas contam como despesa do mês.
- **Categorias:** 40 de fábrica em ordem alfabética (inclui CNPJ, Alimentação, Assinaturas); o usuário pode criar, renomear (por idioma) e apagar, mas **não apaga categoria em uso**.
- **Cabeçalho:** mostra a data atual por extenso (ex.: "04 de Outubro de 2026").
- **Rodapé:** "Desenvolvido por: Willian R Rocha" + data da última versão.

## 6. Android / Capacitor / GitHub Actions

- Capacitor **8.5.2** (core, android, cli). Plugins: local-notifications **8.3.1**, filesystem **8.1.3**, share **8.0.2** (ver `package.json`).
- `appId`: `com.willian.meubolso`; `appName`: "Finanças Pessoais"; `webDir`: `www`.
- Node 22, Java 21 (Temurin), Android platform 36 / build-tools 36.0.0.
- **`patch_android.py`** roda depois de `npx cap add android` e faz: permissão `USE_EXACT_ALARM` no manifest (alertas exatos, Android 13+); `versionCode` e `versionName` vêm do workflow (variáveis `VCODE` e `VNAME`; sem elas usa `RUN` e `1.5.<execução>`); permissão `REQUEST_INSTALL_PACKAGES`, `UpdateFileProvider` (authority `${applicationId}.updates`) e `res/xml/fin_update_paths.xml`; plugin Java **UpdatePlugin** (`AppUpdate`: `info`, `install` e `updateCleanup`); gera ícones de todas as densidades a partir de `icon-512.png` e `icon-foreground.png` (fundo `#820AD1`); troca o splash por tela roxa com ícone; escreve o plugin Java **BackupFolderPlugin** (escolher pasta via Storage Access Framework, gravar backups `meubolso-backup-*.json`, manter só os 10 mais novos) e o `MainActivity.java` que registra os dois plugins.
- **`.github/workflows/apk.yml`** (nome "Gerar APK"): dispara por clique manual ou push em `main`; antes recusava repositório público e hoje só emite um aviso (ver seção 12); na primeira execução cria `signing/release.jks` e `signing/senha.txt` e faz commit deles; instala dependências com `npm ci`; copia `index.html` para `www/`, injeta `capacitor.js`; `cap add android`, patch, `cap sync`; lê a versão do app (seção 12); `gradlew assembleRelease` (até 4 tentativas, com cache do Gradle); `zipalign` + `apksigner` (o SHA-256 da assinatura vai no resumo da execução); sobe o artefato `FinancasPessoais-apk` e publica a Release `v<versão>-<versionCode>` com `FinancasPessoais.apk` (softprops/action-gh-release).
- Plugin nativo é chamado no JS via `PL('BackupFolder')` (métodos `pick`, `status`, `write`). No navegador/PWA o backup em pasta usa a File System Access API (`dirHandle`).

### ⚠️ A chave de assinatura é o ativo mais crítico
A pasta `signing/` do repositório `meubolso-app` (`release.jks` + `senha.txt`) assina todos os APKs. Se for apagada ou recriada, o Android recusa atualizar por cima e o usuário teria de desinstalar (perdendo os dados locais). **Faça uma cópia de `signing/` fora do GitHub** antes de qualquer mudança de conta ou de repositório. **Atenção (20/12/2026):** o repositório virou público com `signing/` no histórico, então a chave deve ser tratada como exposta; ver seção 12.

## 7. Testes feitos no ambiente anterior

Sem navegador real: jsdom + fake-indexeddb, e `@napi-rs/canvas` para o PDF, com scripts de teste que simulavam cliques, lançamentos, cartão, idiomas e geração de PDF. Esses scripts se perderam. Validações práticas que continuam úteis ao alterar o `index.html`: extrair o `<script>` e checar sintaxe com `node --check`; carregar no Playwright (Chromium já vem no ambiente do Claude Code) e conferir erros de console; testar os três idiomas.

## 8. Entrega de uma atualização (fluxo)

1. Editar o `index.html` (e `patch_android.py`/`capacitor.config.json`/workflow só se necessário).
2. Atualizar a data do rodapé (`BUILD_DATE`) **e acrescentar um item novo no início de `APP_HISTORY`** (versão e novidades); sem isso a Release sai com a versão antiga.
3. Entregar os arquivos mudados ao Willian.
4. Ele sobe no repositório `Financas_pessoais` pelo app do GitHub (mesmo nome de arquivo substitui o anterior), a Action roda (cerca de 5 a 10 min; uma execução pode ficar "na fila" esperando a anterior terminar), e ele atualiza por Releases (`FinancasPessoais.apk`), preferindo o botão Update dentro do app. Os dados ficam preservados.

## 9. Histórico das decisões e correções (resumo)

Funcionalidades, na ordem em que surgiram: tela inicial com resumo; fatura do cartão separada; saldo com setas de mês/ano; formulário com categorias; poupança; contas fixas (só este mês ou recorrente por N meses); indicadores (com gráficos horizontais por mês); opções (temas, backup, idioma, categorias); backup interno (7 cópias), externo e em pasta (APK, 10 cópias); PDF; alertas nativos; banco de emojis; três idiomas; velocímetro da meta (opção escolhida: modelo "5", ponteiro igual ao da opção 3 com leve ultrapassagem da escala, barra de faixas); renome para Finanças Pessoais e data no topo.

Bugs já corrigidos (para não reaparecerem): corrida no fechamento de sobreposições (`closeTop` com `S.skip`, limpar timeout e reset de 800 ms); identificador duplicado `sy` no PDF; idioma sendo sobrescrito por `cfg.lang`; separador de milhar perdido em espanhol; menu de categorias que ficava em português após traduzir.

## 10. Pendências

1. **Data de pagamento de conta fixa.** Em `togglePaid(id)` (linha ~3267) o lançamento criado usa `dateInYM(ym, b.day)`, ou seja, o dia de vencimento. Se o vencimento está no futuro, a conta paga já pesa no mês antes da hora, e isso explicou uma diferença de 99,90 nos indicadores que ele estranhou. Proposta recomendada (aguardando confirmação dele): usar a **data de hoje** quando hoje cair dentro do mês exibido, e o dia de vencimento nos demais casos.
2. **Cartão verde "Redução de X%"** no mês em andamento (função `alertBox`, comparação mês × mês anterior): trocar por texto neutro do tipo "mês em andamento", já que comparar um mês incompleto com um fechado induz ao erro. Texto novo precisa entrar nas três línguas em `I18N_ROWS`.
3. **Jogo de paciência (copas) – assunto separado.** Ele pediu, em outra frente, cartas com faces corretas (J, Q, K com ♛/♚/♞ no desenho) e duplo clique que move a carta para a posição certa. Não recebemos o código do jogo; ele precisa enviá-lo. Não tem relação com o app de finanças.

## 11. Limitações conhecidas

- Alertas com o app fechado só funcionam no APK (notificações nativas agendadas); no PWA são limitados.
- Dados ficam apenas no aparelho. Sem backup, trocar de celular ou desinstalar apaga tudo.
- Não há geração de AAB neste projeto (só APK assinado); o Claude pode orientar a produção de AAB se ele quiser publicar na Play Store.

## 12. Função Update (Releases do GitHub), versão 2.1, 20/12/2026

**O que é.** Em Opções há o cartão "Atualização do app" com o botão **Update**, que abre a tela de update (função `updHtml`, bloco "update (Releases do GitHub)" do `index.html`, logo depois de `vOpt`). Selo verde pulsante (círculo `#1D9E75`, "!" `#FAC775`, halo animado; sem animação com "reduzir animações") no ícone de Opções e no botão quando há versão nova que não foi ignorada.

**Fluxo.** O app consulta `https://api.github.com/repos/willianwrr1-oss/Financas_pessoais/releases/latest` (endereço fixo no código, constantes `UPD_REPO` e `UPD_API`). Lê `tag_name`, `published_at`, `body` e o asset `.apk`. Há versão nova quando o `versionCode` da tag é maior que o instalado. Botões: Atualizar agora, Agora não, Ignorar esta versão (depois "Voltar a avisar"). Nada é baixado sem tocar em "Atualizar agora". Busca automática (só com o app aberto): só quando eu pedir, sempre que abrir, uma vez por dia ou uma vez por semana, com horário. Estado em `D.cfg.upd` (`last`, `found`, `ignored`, `freq`, `time`, `lastAuto`). Fora do app (navegador) aparece "Simular nova versão" para ver o layout.

**Instalação dentro do app.** Plugin nativo `AppUpdate` (`UpdatePlugin.java`, gerado pelo `patch_android.py`): `info()` devolve `versionCode` e `versionName` instalados; `install({url})` pede a permissão "instalar apps desconhecidos" se faltar (devolve `need_permission`), baixa em segunda thread (só https, redirecionamentos manuais, progresso pelo evento `updateProgress`), grava em `cache/update/FinancasPessoais.apk`, confere tamanho e nome do pacote e abre o instalador pelo `UpdateFileProvider`. Se o download falhar, o app mostra o motivo e oferece "Baixar pelo navegador" (não abre sozinho). A confirmação final do Android sempre aparece. **A primeira instalação com este recurso é manual** (APK baixado da aba Releases); versões antigas continuam sem o código nativo.

**Versão e Release.** Fonte única da versão: a linha `const APP_HISTORY=[{"v":"2.1","d":"2026-12-20","n":[...]}];` do `index.html` (JSON em uma linha; o primeiro item é a versão atual; `APP_VERSION` deriva dele). O workflow lê essa linha, usa `v` como `versionName`, calcula `versionCode` = minutos desde 1970 (sempre cresce, mesmo se o repositório for recriado), gera `release-notes.md` com as novidades e a linha `versionCode: N`, e publica a Release com tag `v<versionName>-<versionCode>` (ex.: `v2.1-29963193`) e o asset `FinancasPessoais.apk`. O app compara o número depois do hífen. Para lançar uma versão nova: item novo no começo de `APP_HISTORY`, `BUILD_DATE` atualizado, subir `index.html`.

**Antes do Update.** O `versionCode` era o número da execução (pequeno); o novo valor (minutos) é maior, então instala por cima normalmente. A chave de assinatura continua a mesma (`signing/release.jks`, alias `meubolso`).

**Repositório público e a chave.** O Update precisa que o repositório seja público. Como `signing/release.jks` e `signing/senha.txt` estão commitados no histórico, a chave está acessível a qualquer pessoa: alguém poderia assinar um APK falso com ela. Decisão do Willian (20/12/2026): manter a mesma chave para continuar atualizando por cima. O guarda do workflow que recusava repositório público virou apenas um aviso. Se um dia quiser eliminar o risco, é preciso trocar a chave (o Android exigirá desinstalar uma vez; fazer backup antes) e guardar a nova em GitHub Secrets, fora do repositório. Nunca apagar `signing/` sem essa troca planejada.

**Versão 2.1 (20/12/2026).** Build do GitHub validado pelo Willian. Testes locais feitos no Chromium (Playwright) com resposta simulada do GitHub e plugin nativo simulado: verificação, versão nova e igual, erros 404/403/sem internet, selo, ignorar e voltar a avisar, progresso, permissão, falha com botão do navegador, busca ao abrir e tradução em inglês.

**Se algo falhar.** "App não instalado": assinatura diferente da instalada ou `versionCode` menor ou igual; compare o SHA-256 do resumo do Actions. "Atualizar agora" abre o navegador: o app instalado é anterior ao 2.1 ou o código nativo não entrou no build; veja a versão em Update → Versão instalada e a mensagem de erro exibida. Instalado também na Pasta Segura: é uma cópia separada, atualizar nas duas.

### 12.1 Revisão "Update em segundo plano", versão 2.2, 21/12/2026

A 2.1 já baixava e instalava dentro do app; a 2.2 fechou o que faltava:
- **Limpeza do APK baixado:** método nativo `updateCleanup()` (em `UpdatePlugin.java`) apaga tudo em `cache/update/`, exceto se houver download em andamento. O app chama na abertura (`updBoot`). O Android não deixa apagar durante a instalação, então a limpeza acontece na abertura seguinte (vale também para quem desistiu). Cada novo download já apagava o que sobrou antes de começar.
- **Um download por vez:** trava `BUSY` (`AtomicBoolean`) no plugin; um segundo `install` é rejeitado com `busy`. No JS, `updInstall` ignora toque enquanto há progresso. A trava é liberada no `finally` do download.
- **Progresso:** porcentagem quando o total é conhecido; quando não é, a barra fica meio apagada e o texto mostra o tamanho baixado ("Baixando… 2,9 MB"). Eventos de progresso no máximo a cada 250 ms.
- **App antigo:** se o erro do plugin indicar método inexistente ("not implemented"), a tela explica que a versão instalada é antiga e precisa de uma instalação manual do APK em Releases. A tela continua sem abrir o navegador sozinha; o botão "Baixar pelo navegador" é separado.
- **Local do arquivo temporário:** `cache/update/FinancasPessoais.apk`. FileProvider próprio `UpdateFileProvider` (authority `${applicationId}.updates`, XML `res/xml/fin_update_paths.xml`), criado pelo `patch_android.py`.
- **Arquivos alterados em relação à 2.1:** `index.html` e `patch_android.py`. Nenhum arquivo novo; o workflow não mudou.
- **Como conferir depois do build:** Update → "Versão instalada" mostra 2.2; tocar em Atualizar agora, ver a barra, confirmar a instalação, abrir o app e conferir que `cache/update/` ficou vazia (Configurações do Android → Apps → Finanças Pessoais → Armazenamento: o cache não deve crescer com o APK).
- **Testes da 2.2:** Chromium com plugin simulado (limpeza ao abrir, tamanho sem total, porcentagem, toque duplo, app antigo, inglês). `patch_android.py` executado contra projeto Android falso e Java compilado contra stubs. **Ainda não compilado no Gradle nem instalado no aparelho.**
- **Avisos que continuam valendo:** a confirmação final do Android sempre aparece (não há instalação silenciosa sem root); o app instalado na Pasta Segura é uma cópia separada e precisa ser atualizado nas duas.

## 13. Layout para tablet, versão 2.3, 21/12/2026

- **O que é:** a partir de 768 px de largura o app usa um layout próprio de tablet (opção A escolhida entre três propostas). Abaixo disso, o celular fica exatamente como era. Verificado por captura de tela: celular antes e depois, nas 5 abas e na janela de novo lançamento, sem nenhum pixel de diferença.
- **Onde está:** só em `index.html`. Bloco de CSS "tablet (>=768px)" logo após a regra `#bkbar .pill`, mais três mudanças de marcação: a tela Início ganhou as classes `home2` e dois contêineres `hcol` / `hcol2` (no celular são `display:contents`, ou seja, não existem visualmente); as abas Poupança, Fixas, Indicadores e Opções ganharam a classe `cols`; `APP_HISTORY` ganhou a 2.3.
- **Regras:**
  - Entre 768 e 1099 px (tablet em pé): menu lateral estreito de 92 px (ícone e texto abaixo), conteúdo em coluna única de até 760 px, abas Poupança/Fixas/Indicadores/Opções em duas colunas de cartões.
  - A partir de 1100 px (tablet deitado): menu lateral de 208 px com ícone e texto lado a lado; na Início, resumo, cartão, saldo e botão à esquerda e a lista de lançamentos à direita.
  - Janelas de baixo para cima (novo lançamento, filtros) viram janelas centralizadas de até 560 px. Telas cheias (fatura do cartão, Update, categorias) ficam centralizadas em 640 px. Aviso (toast), botão flutuante e faixa de backup foram deslocados para não ficarem sob o menu lateral.
- **Para mexer depois:** qualquer ajuste de tablet vai dentro dos `@media (min-width:768px)`; nunca fora, para não afetar o celular. O marcador de teste é comparar capturas do celular (390×844) antes e depois.
- **Não testado:** instalação real em tablet (testado em Chromium nos tamanhos 820×1180, 1180×820 e 1366×1024). Nenhum arquivo Android mudou; `patch_android.py` e `apk.yml` seguem iguais à 2.2.

## 14. Barras do sistema, versão 2.4, 21/12/2026

- **Problema:** no Android 15 e 16 o app é desenhado em tela inteira, por baixo da barra de status, da barra de navegação e da barra de tarefas do tablet (Samsung). Os cabeçalhos e o menu inferior ficavam sobrepostos (relatado pelo Willian no Tab, 21/12/2026). O `env(safe-area-inset-*)` do CSS vem zerado nesse WebView, então corrigir só no CSS não resolve.
- **Correção (nativa):** em `patch_android.py`, o `MainActivity.java` gerado, depois de `super.onCreate`, coloca um `OnApplyWindowInsetsListener` no conteúdo da janela (`android.R.id.content`) com recuo (`padding`) igual às barras do sistema, ao recorte de tela (`displayCutout`) e ao teclado (`ime`), e devolve `CONSUMED` (assim o CSS não soma o recuo de novo). O fundo da janela (`DecorView`) é roxo `#820AD1`, que aparece atrás das barras; a barra de status segue com ícones claros (`SystemBars` no JS).
- **Limite da 2.4:** a faixa atrás das barras ficava branca (o fundo da janela não aparecia) e o texto branco da barra de status sumia; corrigido na 2.5 (seção 14.1).
- **Arquivos alterados em relação à 2.3:** `index.html` (só `APP_HISTORY`) e `patch_android.py`. Workflow igual.
- **Testes:** `patch_android.py` com sintaxe válida e o `MainActivity` compilado com `javac` contra classes de teste; **não** compilado no Gradle nem testado no tablet. Conferir no aparelho: sem sobreposição em cima e embaixo, nas duas orientações, e com o teclado aberto no formulário de lançamento.

### 14.1 Cor das faixas das barras, versão 2.5, 21/12/2026

- **Problema:** na 2.4 a faixa de cima ficou branca, porque o recuo deixa aparecer o fundo do próprio conteúdo da janela, não o da janela. O texto branco da barra de status (hora, bateria) sumia.
- **Correção:** novo plugin nativo `Bars` (`BarsPlugin.java`, gerado pelo `patch_android.py` e registrado no `MainActivity`). Ele é o fundo do conteúdo da janela: a faixa de cima, com a altura da barra de status, usa a cor do app escolhida em Opções → Cores do aplicativo (`THEME.p`), e o resto, incluindo a faixa de baixo, usa o fundo da tela (`--bg` no tablet, `--card` no celular, que é a cor do menu inferior). Os ícones do Android (status e navegação) ficam claros ou escuros conforme o brilho de cada cor.
- **No `index.html`:** `pushBars()` (junto de `cssHex()`, antes de "regras de cálculo") lê as cores e chama `Bars.set({top, bottom})`. É chamado ao abrir, ao trocar o tema de cor e quando muda o modo claro/escuro ou a largura (celular/tablet).
- **Arquivos alterados em relação à 2.4:** `index.html` e `patch_android.py`. Workflow igual.
- **Testes:** conversão de cores e troca de tema no Chromium; `BarsPlugin` e `MainActivity` compilados com `javac` contra classes de teste. **Não** compilado no Gradle nem testado no tablet. Conferir: faixa de cima na cor do tema, hora e bateria legíveis, faixa de baixo sem branco estranho, em tablet em pé e deitado e depois de trocar a cor do app.

## 15. Novo nome, ícone e abertura, versão 2.6, 21/12/2026

- **Nome:** o app passou a se chamar **Next Finanças** (antes Finanças Pessoais). Mudou o texto visível: `appName` em `capacitor.config.json` (nome sob o ícone), título da página, cabeçalho, relatório em PDF, avisos e mensagens (todas as 24 ocorrências no `index.html`, nos três idiomas). **Não mudou nada técnico:** `appId` `com.willian.meubolso`, chave de assinatura, banco `meubolso`, formato e nome dos arquivos de backup (`meubolso-backup-*`), `app:'meubolso'` no backup, nome do APK na Release (`FinancasPessoais.apk`) e o repositório `Financas_pessoais`. Por isso instala por cima e o Update continua funcionando. Esta documentação ainda usa "Finanças Pessoais" no texto das seções antigas; é o mesmo app.
- **Ícone (opção A, N com seta):** `icon-512.png` (fundo em degradê roxo, N branco com seta verde) e `icon-foreground.png` (432 px, N dentro da zona segura do ícone adaptativo). O fundo plano do ícone adaptativo e do splash do Android 12 passou de `#820AD1` para `#7716C0` (`COR` em `patch_android.py`), próximo ao meio do degradê. O `patch_android.py` continua gerando todas as densidades a partir desses dois PNGs. Os PNGs antigos (carteira R$) ficam substituídos.
- **Abertura animada (opção 3 da segunda rodada):** `#splash` no `index.html` (CSS "abertura animada" antes do bloco de tablet, marcação logo depois de `<body>`). Fundo roxo escuro `#4A0987`; o ícone surge, o N é traçado, a seta fecha em dourado, um pulso dourado e o nome sobem. Na 2.6 durava cerca de 2,6 s; **na 2.7 passou para cerca de 4,6 s** (animação de uns 3,2 s e o resto parada com o nome), e some com esmaecimento; um toque na tela pula. Com "reduzir animações" do Android fica parado por 0,9 s. Roda uma vez a cada abertura do app (inclusive quando o Android o reinicia). Tudo dentro do `index.html`, sem arquivo nativo novo. Para mudar a duração, o valor 4600 (ms) está no script logo abaixo do `#splash`.
- **Arquivos desta versão (todos na raiz do repositório):** `index.html`, `patch_android.py`, `capacitor.config.json`, `icon-512.png`, `icon-foreground.png`. Workflow igual.
- **Testes:** Chromium em celular e tablet: a abertura aparece, some sozinha em cerca de 2,6 s, o toque pula, o app abre com o novo nome no cabeçalho e no título, sem erros de JavaScript; `patch_android.py` com sintaxe válida; ícones renderizados e conferidos visualmente. **Não** fiz o build do Gradle nem testei no aparelho. Conferir após instalar: nome e ícone na tela inicial e na lista de apps (pode levar um instante para o launcher atualizar; se o ícone antigo persistir, reiniciar o launcher), abertura ao abrir, e que os dados continuam lá.

### 15.1 Abertura mais longa, versão 2.7, 21/12/2026

- Pedido do Willian: aumentar 2 segundos. A abertura passou de 2,6 s para 4,6 s. Em vez de só segurar a tela, a animação foi esticada: o ícone surge em 0,9 s, o N é traçado em 1,8 s, a seta fecha aos 2,3 s, o pulso e o nome entram aos 2,2 e 2,5 s, e o conjunto fica parado até 4,6 s. Os tempos estão nas regras `#splash` do CSS (`spTile`, `spDraw`, `spArrow`, `spPulse`, `spRise`) e no `setTimeout` de 4600 ms. Só `index.html` mudou em relação à 2.6.

## 16. Armazenamento online (Google Drive), versão 3.0, 22/12/2026

**Pedido do Willian:** em Opções escolher entre armazenamento interno (como sempre foi) e armazenamento online, para usar o mesmo banco em dois aparelhos. Sem rede, o app guarda a alteração e envia quando voltar a internet. Caminho escolhido: login Google + API do Drive; o navegador abre para entrar, o app guarda o login e, quando precisar refazer, avisa e abre o navegador de novo.

### 16.1 Como funciona
- **Tela:** Opções > "Armazenamento do banco de dados" (`ovOpen('cloud')`, `cloudHtml()`): escolha Interno/Online, campo "ID do cliente Google (Android)", Entrar com Google / Sincronizar agora / Sair, proteção por senha opcional. Modo interno = nada muda e nada vai para a internet.
- **Onde fica na nuvem:** pasta "Next Finanças" no Drive da conta, arquivo `next-financas-banco.json`. Escopo usado: `drive.file` (o app só enxerga o que ele mesmo criou; é o escopo não sensível, sem verificação do Google). Os dois aparelhos precisam usar a **mesma conta Google e o mesmo ID de cliente** (pasta compartilhada por link não é necessária nem funcionaria para gravar).
- **Dados locais:** continuam em IndexedDB e são sempre gravados primeiro. O estado da nuvem fica na chave `cloud` do IndexedDB (login ligado, ids do Drive, base de comparação, exclusões, fila pendente, chave de criptografia). Não entra no backup JSON nem nas cópias internas.
- **Controle de alterações:** `clTrack()` (chamado a cada `persist()`) compara cada lançamento/conta fixa com o último estado conhecido e grava a hora da alteração (`u`); registro apagado vira "lápide" (`tomb`, guardada por 90 dias). Não foi preciso mexer nos pontos de gravação do app.
- **Mesclagem (`clMerge`):** registro a registro, vale a alteração mais recente (empate: vale o local); exclusão mais nova vence edição mais antiga. Configurações compartilhadas: meta, rendimento, categorias, nomes, emojis, juros, metas mensais (mais recente vence). Tema e idioma são de cada aparelho e não sincronizam.
- **Quando sincroniza:** ao abrir, ao voltar ao app, ao voltar a rede (`online`), 2,5 s depois de cada alteração e a cada 60 s (consulta barata: só compara a versão do arquivo no Drive). Se outro aparelho gravou no meio do envio, refaz.
- **Sem rede:** a alteração fica salva no aparelho e marcada como pendente (também depois de fechar o app); sai sozinha quando a conexão voltar.
- **Primeira ligação:** se não existe arquivo na nuvem, envia o do aparelho. Se existe e o aparelho tem dados, pergunta: Mesclar / Usar o da nuvem / Usar o deste aparelho; antes guarda uma cópia interna (`saveSnap`).
- **Senha (opcional, desligada por padrão):** AES-GCM 256 com chave derivada por PBKDF2 (150 mil iterações, SHA-256) da senha; o arquivo no Drive vira `{enc:1, salt, iv, ct}`. A chave derivada fica guardada no aparelho; o outro aparelho pede a senha uma vez. Sem a senha não há como recuperar o banco online (o local continua intacto).

### 16.2 Login no Android (`DriveAuthPlugin`, gerado por `patch_android.py`)
- OAuth 2.0 com PKCE (S256) e `state`, aberto no **navegador do aparelho** (o Google bloqueia login dentro de WebView). Retorno por `com.willian.meubolso:/oauth2redirect`: o `patch_android.py` acrescenta um `intent-filter` (scheme `com.willian.meubolso`) na activity e a `MainActivity` repassa `onNewIntent`/`getIntent` ao plugin.
- O plugin troca o código por token e guarda o *refresh token* em `SharedPreferences` privadas do app (`drive_auth`); o JS recebe só o *access token* (`token()`), renovado sozinho. Métodos: `login({clientId})`, `status()`, `token()`, `logout()`; evento `driveAuth`.
- Se o Google devolver `invalid_grant` (login revogado/expirado), o app marca "login necessário", mostra o aviso "Entre novamente no Google" (no máximo a cada 20 min) e o botão reabre o navegador. As alterações pendentes não se perdem.
- Sem novas dependências npm (`package.json` e lock inalterados); o plugin usa só `HttpURLConnection`.

### 16.3 Configuração única no Google Cloud (feita pelo Willian)
1. console.cloud.google.com > criar projeto (ex.: "Next Financas").
2. APIs e serviços > Biblioteca > ativar **Google Drive API**.
3. Tela de permissão OAuth: tipo **Externo**, nome do app, e-mail de suporte. Em Escopos pode deixar vazio (o app pede `drive.file`). Em **Público** > "Publicar app" (passar de *Testing* para *In production*): em *Testing* o Google expira o login a cada 7 dias. Como o escopo não é sensível, não precisa de verificação.
4. Credenciais > Criar credenciais > ID do cliente OAuth > tipo **Android**: nome de pacote `com.willian.meubolso`; **impressão digital SHA-1** da chave do app (a do `signing/release.jks`, alias `meubolso`, senha em `signing/senha.txt`; comando: `keytool -list -v -keystore release.jks -alias meubolso`). Em "Configurações avançadas" do cliente, ligar **"Ativar esquema de URI personalizado"** (o app usa esse retorno).
5. Copiar o **ID do cliente** (termina em `.apps.googleusercontent.com`) e colar no app, nos dois aparelhos.
6. No app: Opções > Armazenamento do banco de dados > Online > Entrar com Google.
- Se o Google mostrar "app não verificado", é normal para uso próprio: Avançado > continuar.

### 16.4 Testes feitos (Chromium com Drive simulado, dois aparelhos)
Envio inicial; segundo aparelho com dados próprios (pergunta e mescla); recebimento no primeiro; B offline apagando, editando e criando (fica pendente, sobrevive a recarregar a página, sai sozinho ao voltar a rede); exclusão e edição chegam ao outro aparelho; conflito resolvido pela edição mais recente; senha (arquivo sem texto claro, senha errada recusada, senha certa aceita); login expirado (aviso, botão chama o login, dado preservado, pendência enviada após novo login); sem erros de JavaScript. `patch_android.py` com sintaxe válida, manifesto testado (filtro inserido uma vez, repetível) e `DriveAuthPlugin` compilado com `javac` contra stubs.
- **Nunca verificado aqui:** o login Google real, a compilação Gradle e o uso em aparelho (sem rede para o Google neste ambiente). O primeiro teste real é o login; se o Google recusar o retorno, ver 16.5.

### 16.5 Se o login falhar
- "redirect_uri_mismatch"/"invalid request": conferir o passo 4 (esquema de URI personalizado ligado, nome de pacote, SHA-1 da chave que assinou o APK instalado).
- "access_denied": app em *Testing* e conta fora dos usuários de teste; publicar o app (passo 3).
- "O Google recusou a operação" depois de entrar: Drive API não ativada (passo 2).
- Arquivos desta versão (raiz do repositório): `index.html` e `patch_android.py`. Workflow, `package.json`, ícones e `capacitor.config.json` iguais.

### 16.6 Correções, versão 3.0.1, 22/12/2026
- Alteração salva enquanto um envio estava em andamento era marcada como enviada e não subia. Agora um contador (`S.clSeq`) mantém a pendência e reenvia.
- "Mesclar os dois" substituía as categorias e ajustes da nuvem pelos do aparelho. Agora `clJoinCfg` une os dois lados (em conflito, vale a nuvem).
- As duas falhas foram reproduzidas em teste antes da correção; os testes de dois aparelhos passam depois dela. Só `index.html` mudou.
- O retorno por esquema de URI personalizado vem desativado por padrão em clientes Android novos (passo 4 de 16.3 liga). O Google recomenda o SDK Google Identity Services; é a alternativa se o esquema deixar de funcionar.
- Prompt reutilizável para levar a função a outro app: `PROMPT-armazenamento-google-drive.md` (entregue ao Willian em zip, com o código de referência).

### 16.7 Sincronização quase imediata, versão 3.1, 22/12/2026
- Pedido do Willian: enviar no momento e aparecer rápido no outro aparelho. O login Google real já tinha funcionado no aparelho dele (projeto "Nuvem" no Google Cloud, em "Testando": login expira a cada 7 dias).
- Envio 0,3 s após salvar (antes 2,5 s), também ao sair do app; consulta a cada 4 s com o app na tela (antes 60 s), com uma única requisição leve (`fields=version,trashed`). Substitui os tempos citados em 16.1. O horário "sincronizado" mostra a última troca de dados.
- Só vale com o app aberto nos dois aparelhos; fechado, sincroniza ao abrir. Aviso imediato com o app fechado exigiria servidor próprio.
- Correção: na primeira ligação nada é sincronizado antes da escolha Mesclar / nuvem / aparelho (a consulta automática podia passar na frente).
- Testes (Drive simulado): 1 a 3 s entre aparelhos; parados, só consultas leves; escolha inicial com senha. Tempo real no Google ainda não medido. Só `index.html` mudou.
